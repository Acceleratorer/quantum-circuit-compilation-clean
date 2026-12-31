"""Compare the baseline and two-guard Step-A InvSqrt builds with exact replay."""
from __future__ import annotations

import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[4]
EXP = Path(__file__).resolve().parent
BASE_CONFIG = ROOT / "tmp/github_publish/experiments/exp-008/kaggle_output/exp008/config.json"


def build_one(generate, config: dict, work: Path, out: Path, guard_bits: int):
    original = generate.Bd.build_hsplit

    def build_hsplit(tables, prm, opts, layout, angles):
        opts.gA = guard_bits
        return original(tables, prm, opts, layout, angles)

    generate.Bd.build_hsplit = build_hsplit
    logs: list[str] = []
    try:
        result = generate.run(
            config,
            str(work),
            str(out),
            workers=8,
            nbatch=16,
            log=lambda *parts: logs.append(" ".join(map(str, parts))),
        )
    finally:
        generate.Bd.build_hsplit = original
    return result, logs


def main():
    sys.path.insert(0, str(ROOT / "tmp/github_publish/src"))
    from invsqrt import generate  # noqa: PLC0415

    config = json.loads(BASE_CONFIG.read_text(encoding="utf-8"))
    work = EXP / "out/work"
    work.mkdir(parents=True, exist_ok=True)
    all_logs = []
    runs = {}
    for guard_bits in (1, 2):
        result, logs = build_one(
            generate,
            config,
            work,
            EXP / f"out/invsqrt-gA{guard_bits}.kmb",
            guard_bits,
        )
        assert result["model"]["pass"], result["model"]
        all_logs.extend([f"gA={guard_bits}: {line}" for line in logs])
        runs[str(guard_bits)] = {
            "model": result["model"],
            "raw": result["raw"],
            "exact_stats": result["exact_stats"],
            "final": result["final"],
            "seconds": result["seconds"],
            "tables_sha256": result["tables_sha256"],
        }

    base, candidate = runs["1"]["final"], runs["2"]["final"]
    output = {
        "experiment": "exp-386-invsqrt-structural-screen",
        "status": "PASS_EXACT_REWRITE_AND_SAMPLED_PHASE_CHECK",
        "decision": "NO_GO_GA2_STEP_A_GUARD",
        "question": "Does a two-bit Step-A guard replace the one-bit guard's two high-correction additions with a cheaper single addition?",
        "change": "Opts.gA=2 for the exact existing Step-A signed-digit path; all other config, fit tables, angles, and window plan are shared with gA=1.",
        "same_tables_sha256": runs["1"]["tables_sha256"] == runs["2"]["tables_sha256"],
        "validation": {
            "exact_rewrite_domain_size": 3133452,
            "exact_rewrite_scope": "src/invsqrt/exact.py tracks all legal input values while removing value-provably redundant gates; it is not a full-circuit phase verifier.",
            "sampled_phase_check_shots_per_build": 4096,
            "sampled_phase_check_includes_boundary_inputs": True,
            "official_full_verifier_run": False,
        },
        "runs": runs,
        "delta_final": {
            "qubits": candidate["Q"] - base["Q"],
            "sampled_mean_toffoli": candidate["toffoli_sampled_mean"] - base["toffoli_sampled_mean"],
            "rotations": candidate["rot"] - base["rot"],
            "cost": candidate["cost"] - base["cost"],
            "max_static_toffoli": candidate["max_toffoli"] - base["max_toffoli"],
        },
        "scope": "Exact-domain validation is on the local source-generated InvSqrt build, not the current Kaggle V4 archive. This screen does not imply a score improvement.",
    }
    serialized = json.dumps(output, indent=2) + "\n"
    (EXP / "result.json").write_text(serialized, encoding="utf-8")
    (ROOT / "evals/2026-12-31-exp386-invsqrt-ga2-screen.json").write_text(
        serialized, encoding="utf-8"
    )
    (EXP / "run.log").write_text("\n".join(all_logs) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in output.items() if k != "runs"}, indent=2))
    print(json.dumps({"gA1": base, "gA2": candidate}, indent=2))


if __name__ == "__main__":
    main()
