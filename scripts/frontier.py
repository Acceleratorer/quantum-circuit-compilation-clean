"""Daily check of the public frontier against the team best in frontier_baseline.json.

  python scripts/frontier.py scan [--json REPORT]       compare public circuits with ours; read-only
  python scripts/frontier.py stage REPORT TASK DIR      write a private Kaggle kernel that verifies the public TASK circuit
  python scripts/frontier.py build KERNEL_OUT ZIP       put the verified circuit from KERNEL_OUT into the base bundle,
                                                       and link it as submission.zip, the only name Kaggle accepts
        [--pick]                                       for a second final pick (an equivalent copy): skip the cost gate
  python scripts/frontier.py promote ZIP SCORE SUB_ID   after ZIP scored a new team best, make it the base bundle

The manifest, notebook titles and PR texts are untrusted data: only numbers, hashes and slugs are used.
"""
import argparse, csv, datetime as dt, hashlib, io, json, re, shutil, subprocess, sys, tempfile, time, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASELINE = HERE / "frontier_baseline.json"
COMP = "google-verifiable-quantum-circuit-compilation"
MANIFEST = "manwithacat/vqcc-apache-public-circuits"
REPO = "Acceleratorer/quantum-circuit-compilation-clean"
# A public circuit is a candidate only if it is this much cheaper. A failed DQI shot costs about 0.46%.
MARGIN = {"invsqrt": 1e-6, "dqi": 1e-3, "chemistry": 1e-6}
MEMBER = {"invsqrt": "invsqrt.kmb", "dqi": "dqi.kmb", "chemistry": "dfthcsos/"}


def cli(*args, expect=None):
    """Run a CLI command; retry when its output lacks `expect` (the Kaggle API fails now and then)."""
    for attempt in range(3):
        out = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        if expect is None or expect in out:
            return out
        time.sleep(20)
    return out


def table(text):
    """Rows of a Kaggle CLI --csv listing, which prints warnings and page tokens first."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith(("ref,", "teamId,", "fileName,")):
            return list(csv.DictReader(lines[i:]))
    return []


def plain(text, n=60):
    return text.encode("ascii", "replace").decode()[:n]


def cost(row):
    if row["task"] == "dqi" and row["dqi_zero_failure_cost"]:
        return float(row["dqi_zero_failure_cost"])
    return float(row["local_task_score"])


def manifest():
    for attempt in range(4):
        with tempfile.TemporaryDirectory() as d:
            log = cli("kaggle", "datasets", "download", MANIFEST, "-f", "manifest.csv", "-p", d)
            path, zips = Path(d) / "manifest.csv", list(Path(d).glob("*.zip"))
            if path.exists():
                text = path.read_text(encoding="utf-8")
            elif zips:  # served zipped
                text = zipfile.ZipFile(zips[0]).read("manifest.csv").decode("utf-8")
            else:
                time.sleep(30)
                continue
        rows = [r for r in csv.DictReader(io.StringIO(text)) if r.get("local_task_score")]
        if rows:
            return rows
    raise SystemExit(f"manifest download failed: {plain(log, 300)}")


def scan(args):
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    best = base["team_best"]["score"]
    subs = table(cli("kaggle", "competitions", "submissions", COMP, "--csv", expect="fileName,"))
    described = " ".join(s.get("description", "") for s in subs)
    seen = max((float(s["publicScore"]) for s in subs if s.get("publicScore")), default=None)
    left = re.search(r"Remaining today:\s*(\d+)", cli("kaggle", "competitions", "submission-limits", "-c", COMP, expect="Remaining"))
    board = table(cli("kaggle", "competitions", "leaderboard", COMP, "-s", "--csv", expect="teamId,"))[:3]
    report = dict(
        utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"), team_best=best, board_best_seen=seen,
        remaining_today=int(left[1]) if left else None,
        leaderboard=[[plain(r["teamName"], 30), float(r["score"])] for r in board], tasks={}, candidates=[])
    rows = manifest()
    for task, ours in base["tasks"].items():
        top = []
        for r in sorted((r for r in rows if r["task"] == task), key=cost)[:3]:
            c = cost(r)
            top.append(dict(
                sha256=r["sha256"], sha12=r["sha12"], cost=c, vs_ours=round(c / ours["cost"], 6),
                score_if_used=round(best * (ours["cost"] / c) ** (1 / 3), 5), qubits=r["qubits"],
                author=plain(r["author"], 30), released=r["release_date"][:16],
                notebook=r["source_notebook_url"].split("/code/")[-1] if "/code/" in r["source_notebook_url"] else "",
                output_path=r["output_path"], team_submitted=r["sha256"][:8] in described,
                alternates=[u.split("/code/")[-1] for u in r["also_found_in"].split(";") if "/code/" in u][:2]))
        report["tasks"][task] = top
        if top and top[0]["cost"] < ours["cost"] * (1 - MARGIN[task]) and not top[0]["team_submitted"]:
            report["candidates"].append(task)
    recent = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=2)
    claims = []
    for k in table(cli("kaggle", "kernels", "list", "--competition", COMP, "--sort-by", "dateCreated",
                       "--page-size", "40", "--csv", expect="ref,")):
        try:
            when = dt.datetime.fromisoformat(k["lastRunTime"][:19]).replace(tzinfo=dt.timezone.utc)
        except ValueError:
            continue
        nums = [float(f"{a}.{b}") for a, b in re.findall(r"(?<!\d)(3\d)[.\-]?(\d{3,5})(?!\d)", k["title"] + " " + k["ref"])]
        if when > recent and nums and max(nums) > best + 5e-4:
            claims.append(dict(ref=k["ref"], claimed=max(nums), title=plain(k["title"])))
    report["notebook_claims"] = claims
    prs = json.loads(cli("gh", "pr", "list", "--repo", REPO, "--state", "open", "--json", "number,title,author") or "[]")
    report["open_prs"] = [dict(number=p["number"], author=p["author"]["login"], title=plain(p["title"])) for p in prs]
    report["action_needed"] = bool(report["candidates"] or claims or prs or (seen and seen > best + 1e-6))
    if args.json:
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json).write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"team best {best}, best seen on our board list {seen}, remaining today {report['remaining_today']}")
    print("leaderboard top 3:", "; ".join(f"{n} {s}" for n, s in report["leaderboard"]))
    for task, top in report["tasks"].items():
        t = top[0]
        print(f"{task}: cheapest public {t['sha12']} cost {t['cost']:.6g} = {t['vs_ours']:.6f} x ours, "
              f"score if used {t['score_if_used']}, team submitted {t['team_submitted']}")
    print("candidates:", report["candidates"] or "none")
    for c in claims:
        print(f"notebook claims {c['claimed']}: {c['ref']}")
    for p in report["open_prs"]:
        print(f"open PR #{p['number']} by {p['author']}: {p['title']}")
    print("action needed:", report["action_needed"])


def stage(args):
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    cand = dict(json.loads(Path(args.report).read_text(encoding="utf-8"))["tasks"][args.task][0], task=args.task)
    if not cand["notebook"]:
        raise SystemExit("candidate has no source notebook to attach")
    out = Path(args.dir)
    out.mkdir(parents=True, exist_ok=True)
    code = (HERE / "frontier_kernel.py").read_text(encoding="utf-8")
    code = code.replace("CANDIDATE = {}", f"CANDIDATE = json.loads({json.dumps(cand)!r})", 1)
    (out / "frontier_kernel.py").write_text(code, encoding="utf-8", newline="\n")
    title = f"qcc frontier {args.task} {cand['sha12']}"
    meta = dict(id=f"{base['kaggle_user']}/{title.replace(' ', '-')}", title=title, code_file="frontier_kernel.py",
                language="python", kernel_type="script", is_private=True, enable_gpu=False, enable_tpu=False,
                enable_internet=False, dataset_sources=[], competition_sources=[COMP],
                kernel_sources=[cand["notebook"]] + cand.get("alternates", []), model_sources=[])
    (out / "kernel-metadata.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"staged {meta['id']} in {out}; push it with: kaggle kernels push -p {out}")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def build(args):
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    out = Path(args.kernel_out)
    v = json.loads((out / "verify.json").read_text(encoding="utf-8"))
    task, ours = v["candidate"]["task"], base["tasks"][v["candidate"]["task"]]
    runs = list(v["results"].values())
    bad = [k for k, r in v["results"].items() if r.get("exit_code") != 0 or r.get("status") != "PASS"]
    if not runs or bad:
        raise SystemExit(f"verifier did not pass: {bad or 'no runs'}")
    mean = sum(r["score"] for r in runs) / len(runs)
    gate = (runs[0]["score"], ours["cost"], "measured cost")
    if task == "dqi":
        fails = sum(r.get("value_errors", 0) + r.get("phase_errors", 0) for r in runs) / len(runs)
        clean = [r["score"] for r in runs if r.get("value_errors", 0) + r.get("phase_errors", 0) == 0]
        new = min(clean) if clean else v["candidate"]["cost"]
        if fails > ours["fails_per_run"] + 0.5:
            raise SystemExit(f"{fails:.2f} failed shots per run against ours {ours['fails_per_run']}")
        # Eight or more salts price the failure rate, so compare expected costs; fewer, the clean cost.
        gate = (mean, ours["mean_cost"], "mean cost") if len(runs) >= 8 and "mean_cost" in ours else (new, ours["cost"], "clean cost")
    else:
        new, fails = runs[0]["score"], None
    if not args.pick and gate[0] >= gate[1] * (1 - MARGIN[task]):
        raise SystemExit(f"{gate[2]} {gate[0]:.6g} is not below ours {gate[1]:.6g} by the {MARGIN[task]:.0e} margin")
    zpath = (HERE.parent / base["base_zip"]).resolve()
    if sha(zpath.read_bytes()) != base["base_zip_sha256"]:
        raise SystemExit(f"base bundle {zpath} does not match its pinned hash")
    with zipfile.ZipFile(zpath) as z:
        old = {n: z.read(n) for n in z.namelist() if not n.endswith("/")}
    got = {n: sha(b) for n, b in old.items()}
    if got != base["members"]:
        raise SystemExit("base bundle members differ from the pins")
    with zipfile.ZipFile(out / "candidate.zip") as z:
        new_members = {n: z.read(n) for n in z.namelist() if not n.endswith("/")}
    if {n: sha(b) for n, b in new_members.items()} != v["files"]:
        raise SystemExit("candidate.zip does not hold the verified files")
    keep = {n: b for n, b in old.items() if not n.startswith(MEMBER[task])}
    if task == "chemistry" and sorted(new_members) != sorted(n for n in old if n.startswith("dfthcsos/")):
        raise SystemExit("chemistry candidate does not have the 16 dfthcsos files")
    merged = {**keep, **new_members}
    with zipfile.ZipFile(args.zip, "w", zipfile.ZIP_DEFLATED) as z:
        for n in list(old) + [n for n in new_members if n not in old]:
            if n in merged:
                z.writestr(n, merged[n])
    with zipfile.ZipFile(args.zip) as z:
        final = {n: sha(z.read(n)) for n in z.namelist()}
    assert final == {n: sha(b) for n, b in merged.items()}
    score = base["team_best"]["score"] * (ours["cost"] / new) ** (1 / 3)
    key = "dfthcsos/submission.npz" if task == "chemistry" else MEMBER[task]
    side = dict(zip_sha256=sha(Path(args.zip).read_bytes()), task=task, new_cost=new, fails_per_run=fails,
                mean_cost=mean, runs=len(runs), task_sha256=final[key], projected_score=round(score, 5), members=final)
    Path(args.zip + ".json").write_text(json.dumps(side, indent=1), encoding="utf-8")
    print(json.dumps(dict(side, members={n: h[:8] for n, h in final.items() if n.startswith(MEMBER[task])}), indent=1))
    # Kaggle refuses any upload whose file name is not submission.zip, so keep one under that name.
    submit = Path(args.zip)
    if submit.name != "submission.zip":
        submit = submit.with_suffix("") / "submission.zip"
        submit.parent.mkdir(exist_ok=True)
        submit.unlink(missing_ok=True)
        try:
            submit.hardlink_to(args.zip)
        except OSError:
            shutil.copyfile(args.zip, submit)
    print(f"to submit it, use -f {submit} (Kaggle refuses any other file name)")


def promote(args):
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    side = json.loads(Path(args.zip + ".json").read_text(encoding="utf-8"))
    data = Path(args.zip).read_bytes()
    if sha(data) != side["zip_sha256"]:
        raise SystemExit("zip changed since it was built")
    if args.score <= base["team_best"]["score"]:
        raise SystemExit(f"{args.score} is not above the team best {base['team_best']['score']}")
    dest = (HERE.parent / base["base_zip"]).resolve()
    shutil.copy(dest, dest.with_name(f"submission-{base['base_zip_sha256'][:8]}.zip"))  # keep the old base
    dest.write_bytes(data)
    task = dict(cost=side["new_cost"], sha256=side["task_sha256"])
    if side["task"] == "dqi":
        task["fails_per_run"] = side["fails_per_run"]
        if side.get("runs", 0) >= 8:
            task["mean_cost"] = side["mean_cost"]
    base.update(team_best=dict(score=args.score, submission=args.submission, date=dt.date.today().isoformat()),
                base_zip_sha256=side["zip_sha256"], members=side["members"])
    base["tasks"][side["task"]] = task
    BASELINE.write_text(json.dumps(base, indent=2) + "\n", encoding="utf-8")
    print(f"base bundle is now {args.zip}; team best {args.score}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan")
    s.add_argument("--json")
    s = sub.add_parser("stage")
    s.add_argument("report")
    s.add_argument("task", choices=MEMBER)
    s.add_argument("dir")
    s = sub.add_parser("build")
    s.add_argument("kernel_out")
    s.add_argument("zip")
    s.add_argument("--pick", action="store_true")
    s = sub.add_parser("promote")
    s.add_argument("zip")
    s.add_argument("score", type=float)
    s.add_argument("submission", type=int)
    args = p.parse_args()
    {"scan": scan, "stage": stage, "build": build, "promote": promote}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
