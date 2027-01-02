# January 2 public-kernel frontier refresh

## Capture

- Full public leaderboard CSV member: `google-verifiable-quantum-circuit-compilation-publicleaderboard-2027-01-02T17:18:28.csv`.
- Receipt capture: 2027-01-02 17:18:48 UTC.
- AnhBaChaCu: 775 / 6,301 at 34.07063; Entangled Team: 38.59177.
- Latest account submissions: refs 60858121 and 60856815, both COMPLETE at 34.07063.

## Commands

```powershell
kaggle competitions leaderboard google-verifiable-quantum-circuit-compilation --download --path <staging> --quiet
kaggle competitions submissions google-verifiable-quantum-circuit-compilation --format json --page-size 10
kaggle kernels list --competition google-verifiable-quantum-circuit-compilation --sort-by dateRun --page-size 20 --format json
kaggle kernels pull youdai0429/34-07082-phase-correction-fork-check --path <staging> --metadata
kaggle kernels output youdai0429/34-07082-phase-correction-fork-check --path <staging> --file-pattern 'decoder\.json' --quiet
kaggle kernels pull mrkunkun/34-07082-exact-public-portfolio-quantum --path <staging> --metadata
kaggle kernels output mrkunkun/34-07082-exact-public-portfolio-quantum --path <staging> --file-pattern '^submission\.zip$' --quiet
kaggle kernels pull mzishran/vqcc-exact-invsqrt-chem-optimizer --path <staging> --metadata
kaggle kernels output mzishran/vqcc-exact-invsqrt-chem-optimizer --path <staging> --file-pattern 'v51_invsqrt_chem_report\.json' --quiet
```

## Result

The 34.07082 phase-correction lead is DQI hash `fd89f5dc…`, already audited in
Exp-450. Its default sample has zero errors, while a second local salt had one
value error and the three-panel mean cost was worse than V40. The independent
Mrkunkun reproduction fails while locating its expected parent archive. The
MZishran optimizer accepts no InvSqrt or Chemistry cost reduction. None of
these outputs supports a new submission. See [Exp-457](../experiments/exp-457-public-frontier-refresh/README.md)
and its [structured receipt](../evals/2027-01-02-exp457-public-frontier-refresh.json).
