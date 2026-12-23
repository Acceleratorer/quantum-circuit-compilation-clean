# Quantum Circuits

> **Exp-f175 through exp-f188 public chemistry warning.** [Exp-f193](experiments/exp-f193/README.md) found that 14 public chemistry loaders pass sequential verification but disagree with the documented XOR on other target words. The [exp-f207 rebuild](experiments/exp-f207/README.md) replaces those loaders.

Research log and reproducible tooling for the Google Quantum AI Verifiable Quantum Circuit Compilation competition.

## December 23, 2026

| Measurement | Score |
|---|---:|
| [Kaggle leader](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/leaderboard), Entangled Team | 36.97325 |
| [Latest account submission 60284485](evals/2026-12-23-leaderboard.json), labeled exp308 | 33.81236 |
| [Exp-f188 sequential benchmark only](experiments/exp-f188/results.json) | 33.83033 |
| [Exp-f207 full XOR rebuild](experiments/exp-f207/results.json), local projection | 33.36308 |

The account trails by **3.16089**. The new loaders preserve the angle words and pass the official verifier and all 658,260 alternate-target probes. Their added cost lowers the projected score. Neither local archive has been submitted. See the [audit and comparisons](log/2026-12-23-xor.md) and [cost targets](milestone/2026-12-23-frontier.md). Public component reuse carries no claim of prize eligibility.

- [Rebuild and check the archive](module/public-portfolio.md) with Kaggle CLI and the pinned manifest.
- [Exp-f176](experiments/exp-f176/README.md) rules out 33 isolated gate substitutions in the V6 cleanup.
- [Experiment index](experiments/INDEX.md) and [earlier progress](log/2026-12-10-readme-history.md).

## Layout

- `experiments/` — numbered experiments, resource screens, and verifier receipts.
- `src/` and `module/` — generators, attributed ports and module references.
- `evals/` — leaderboard snapshots and score-equivalence calculations.
- `tests/` — receipt and source-screen checks.
- `log/` and `milestone/` — dated progress records and resource gates.
- `knowledge/` — active directions, decisions, and claims.
- `kaggle/` and `literature/` — competition source notes and research papers.

## November public reference portfolio

This reference portfolio combined the 44-qubit inverse and chemistry files from
[`Bori's Gap-3 / C43 kernel`](https://www.kaggle.com/code/boristown/qcc-gap-3-residue-repair-and-c43-native-compiler)
with the previously scored DQI from
[`Asterios's kernel`](https://www.kaggle.com/code/asteriospanoras/qcc-atlas-toolkit-in-notebook-chemistry-refit).
Its local zero-error geometric mean is `28.1402768383`; Kaggle submission
`58479383` scored `28.14028`. The `2026-11-20T17:14:49Z` snapshot ranked the
team **1079**; the `2026-11-21T12:55:34Z` snapshot ranked it **1202**; the
`2026-11-22T23:05:56Z` snapshot ranked it **1353**; the
`2026-11-23T00:16:46Z` snapshot ranked it **1356**; the
`2026-11-23T02:43:43Z` snapshot ranked it **1368**; and the latest
`2026-11-23T04:27:24Z` snapshot ranks it **1372**, with a `5.71251`-point gap
to rank 1.
The earlier `2026-11-20T01:43:00Z` snapshot ranked it 981.
The hash-verified 18-member archive has SHA-256
`4ccce01059e6d5c769e80a8091cc08a8c05a38588fc10a3877524412dd9e95cf`.
The downloaded archive was removed from local staging; its hash, member hashes,
and verifier evidence remain in [the evaluation record](evals/2026-11-18-bori-frontier-hybrid.json)
and [the cleanup manifest](cleanup/2026-11-19-staging-artifact-prune-manifest.json).
This public portfolio is a measurement reference, not a source-owned candidate.

This improves the previous public score `28.05962` by `0.08066`.

A later public portfolio's published verifier receipt reports three PASS
results and a local geometric mean of `28.23163`; it would fall near rank 72
in that leaderboard snapshot. It was not submitted: the standing user decision
requires our own generator for every submitted circuit.
Its receipts and source hashes are recorded in
[`evals/2026-11-18-ozertuu-282316.json`](evals/2026-11-18-ozertuu-282316.json).

This archive is a leaderboard probe assembled from public compiled circuit
files. The tracked source has not yet been shown to regenerate every exact
member, so this result is not treated as prize-ready. Future submissions must
be built by our own attributed generators and accompanied by exact-output
hashes.

## Historical source builds

The exp-062/063/064 members are source-built and verifier-checked. The best
eligible source-owned result is exp-065 at `28.71611`. Its DQI from exp-063 is
`356,677.49` mean T at `Q=890`; the historical `205,608.39T` gate used the
older exp-065 component costs. With exp-085 Invsqrt and exp-074 V20 chemistry,
the November score-equivalent tie gate is `275,376.53T` at Q=890 under the fixed
repetition factor. Exp-089's QV2 source rebuild passed the verifier but remains
22.19% above this gate. Exp-082 and exp-074 used DQI/Invsqrt inputs excluded by
exp-056 and are historical measurements only. See the
[source-owned archive milestone](milestone/2026-11-23-source-owned-archive.md),
[exp-082 evaluation](evals/2026-11-26-exp082-source-built-v22-chemistry.json),
the [exp-089 evaluation](evals/2026-11-27-exp089-qv2-dqi-source.json), and
[current leaderboard gate](evals/2026-11-27-live-gate-153613Z.json).

Rebuild the local archive with:

```powershell
python experiments/exp-014/package_candidate.py `
  --invsqrt <path-to-invsqrt.kmb> `
  --dqi <path-to-tagged-dqi.kmb> `
  --chem-dir <path-to-dfthcsos> `
  --out <path-to-submission.zip>
```

## Reproducibility rule

Every candidate that is submitted must have a receipt containing member hashes, the archive SHA-256, verifier status, and the exact salt/shot settings. Do not commit credentials or generated circuit binaries.

