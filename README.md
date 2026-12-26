# Quantum Circuits

Research log and reproducible tooling for the Kaggle competition [Google Quantum AI: Verifiable Quantum Circuit Compilation](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation). The repository keeps generators, verifier receipts, provenance and experiment notes. Compiled circuits and submission ZIPs stay outside Git; SHA-256 receipts identify them.

## Status on 2026-12-26

| | Score |
|---|---:|
| Team best, submission 60476635 (rank 468 of 5,677) | **33.95324** |
| Kaggle leader (Entangled Team) | 37.99796 |
| Gap | 4.04472 |

The score is the geometric mean of `reference cost / cost` over three tasks. Closing the gap needs the product of the three costs to fall **28.7%**.

| Task | Our cost | Reference | Ratio | Cost to tie alone |
|---|---:|---:|---:|---:|
| InvSqrt | 58,597.44 | 2,076,774.23 | 35.44 | 41,806 |
| DQI | 304.33 B | 24,439 B | 80.30 | 217.1 B |
| Chemistry (FeMoCo) | 244.00 M | 3,355.60 M | **13.75** | 174.1 M |

The best submission pairs a public InvSqrt and public chemistry loaders ([exp-c003](experiments/exp-c003/README.md)) with a copy of a public DQI decoder that has its own verifier draw ([exp-c005](experiments/exp-c005/README.md), [exp-c006](experiments/exp-c006/README.md)). Every component is a public compiled circuit that we verified ourselves. None comes from a generator we own, so this is not a prize-eligible result.

> **Chemistry warning.** [Exp-f193](experiments/exp-f193/README.md) and [exp-f226](experiments/exp-f226/README.md) show that 14 public chemistry loaders pass the sequential verifier but do not compute the documented XOR for arbitrary target words. The full-XOR rebuild ([exp-f229](experiments/exp-f229/README.md), submission 60327337) is the honest benchmark for that specification.

## Where to start

- **Current plan and lever map:** [knowledge/plan.md](knowledge/plan.md), [milestone/2026-12-23-frontier.md](milestone/2026-12-23-frontier.md)
- **Rebuild and check the best archive:** [module/public-portfolio.md](module/public-portfolio.md)
- **Every experiment, with status and result:** [experiments/INDEX.md](experiments/INDEX.md)
- **Competition rules, data and metric:** [competition.md](competition.md)
- **Papers and sources:** [literature/INDEX.md](literature/INDEX.md), [kaggle/INDEX.md](kaggle/INDEX.md)
- **How we work, numbering and submitting:** [CONTRIBUTING.md](CONTRIBUTING.md)
- **Earlier front pages:** [log/2026-12-23-readme-history.md](log/2026-12-23-readme-history.md), [log/2026-12-10-readme-history.md](log/2026-12-10-readme-history.md)

## Layout

| Folder | Contents |
|---|---|
| `experiments/` | One folder per experiment: README with frontmatter, scripts, `results.json`, receipts. `exp-NNN` is the main line; `exp-fNNN` is FinnVnoi's line. |
| `src/` | Generators and shared tools: `invsqrt/`, `dqi/`, `angleload/`, `chemistry/`, `tools/`. |
| `module/` | Short operational guides for packaging, hashing and rebuilding archives. |
| `tests/` | Receipt checks and unit tests for the generators and screens. |
| `evals/` | Leaderboard snapshots, verifier outputs and score-equivalence calculations. |
| `log/` | Dated progress records. |
| `milestone/` | Cost targets and frontier summaries at key points. |
| `knowledge/` | Plan, decisions, claims and active directions. |
| `kaggle/`, `literature/` | Notes on Kaggle notebooks, discussions and papers. |
| `scripts/` | Repository maintenance, such as `build_index.py`. |
| `approvals/`, `cleanup/` | Submission approvals and pruning manifests for local artifacts. |

## Setup

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt pytest
.venv\Scripts\python -m pytest -q tests
```

The official verifiers and sample data come from `kaggle competitions download google-verifiable-quantum-circuit-compilation`. Unzip them to `data/`, which Git ignores.

On Windows, `tests/test_m15_lifetime.py` and `tests/test_nonlinear_pairs.py` fail because their compiled helper exits with status 5 or 6. The other tests pass.
