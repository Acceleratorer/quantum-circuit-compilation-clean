"""Run the official DQI verifier for a fixed salt panel in parallel."""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERIFIER = ROOT / "tmp" / "competition_data_refresh" / "verifiers" / "dqi" / "verify_submission_dqi.py"
PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"


def run_one(args: tuple[Path, str, int, int]) -> dict:
    candidate, salt, shots, workers = args
    cmd = [str(PYTHON), str(VERIFIER), str(candidate), "--salt", salt,
           "--num-shots", str(shots), "--max-workers", str(workers)]
    proc = subprocess.run(cmd, cwd=VERIFIER.parent, text=True, capture_output=True)
    try:
        parsed = json.loads(proc.stdout)
    except json.JSONDecodeError:
        parsed = {"status": "ERROR", "stdout_tail": proc.stdout[-2000:],
                  "stderr_tail": proc.stderr[-2000:]}
    parsed.update(candidate=str(candidate), salt=salt, returncode=proc.returncode)
    return parsed


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("candidate", type=Path)
    ap.add_argument("--salt", action="append", dest="salts", required=True)
    ap.add_argument("--shots", type=int, default=102400)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--parallel", type=int, default=4)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    candidate = args.candidate.resolve()
    jobs = [(candidate, salt, args.shots, args.workers) for salt in args.salts]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.parallel) as pool:
        results = list(pool.map(run_one, jobs))
    failures = [r for r in results if r.get("status") != "PASS" or
                (r.get("value_errors", 0) + r.get("phase_errors", 0)) > 0]
    summary = {"candidate": str(candidate), "shots": args.shots, "salts": args.salts,
               "results": results, "screen": "PASS" if not failures else "REJECT_FAILURES",
               "failure_runs": len(failures), "parallel": args.parallel}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"screen": summary["screen"], "failure_runs": len(failures),
                      "out": str(args.out)}, indent=2))
    raise SystemExit(0 if not failures else 2)


if __name__ == "__main__":
    main()
