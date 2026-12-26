# 2026-12-25: daily public-frontier scan

A scheduled Claude task runs `scripts/frontier.py` every morning at 07:30 Vietnam time (00:30 UTC), just after the submission quota resets.

## What it does

1. `scan` compares the cheapest public circuit per task, from the manifest of [manwithacat/vqcc-apache-public-circuits](https://www.kaggle.com/datasets/manwithacat/vqcc-apache-public-circuits), with the team's pinned circuits in [`scripts/frontier_baseline.json`](../scripts/frontier_baseline.json). It also reports the leaderboard top 3, the team's submissions left today, recent notebook titles that claim more than the team best, and open pull requests.
2. A public circuit is a candidate only if the team has not submitted it and it is cheaper than ours by more than 1e-6 (inverse, chemistry) or 0.1% (DQI, where each failed shot costs about 0.46%).
3. `stage` writes a private Kaggle CPU kernel ([`scripts/frontier_kernel.py`](../scripts/frontier_kernel.py)) that attaches the notebook that published the circuit plus two notebooks that also carry it, finds the file by SHA-256, and runs the unmodified official verifier: DQI at four salts, one after another.
4. `build` refuses unless every verifier passed, the measured cost beats ours, DQI fails no more than 0.5 shots per run above ours, and every member hash matches. Only then does it put the verified files into the base bundle (`../daily-scan/base/submission.zip`, the team best: 33.95324 since 2026-12-26). It also links the result as `<bundle name>/submission.zip`, the file to submit: Kaggle refuses any other file name (found 2026-12-26).
5. The task submits at most once per run, only if a submission is left that day, and runs `promote` when the board score is a new team best.

## Tests on 2026-12-25

- Scan: no candidate. Cheapest public DQI `e00da566` is 0.0575% below ours (under the margin), inverse and chemistry equal ours.
- Chemistry kernel on `ea0a2ed2273b`: found in the notebook's `submission.zip`, official verifier PASS at 243,995,920.0475. `build` refused it: not cheaper than ours (243,995,920.0542).
- DQI kernel on `e00da566`, first version: three of four verifiers running at once were killed (exit -9, out of memory) and the fourth took 25 minutes instead of 6. `build` refused it. The kernel now runs them one after another: version 3 passed all four (0, 2, 0, 0 failed shots, about 7 minutes each), and `build` refused it, 0.058% cheaper than ours, under the 0.1% margin.
- `build` and `promote` on a sandbox copy of the baseline: merged bundle of 18 members with all hashes checked; `promote` keeps the old base and refuses a score that is not a new best.
- A notebook from 2026-12-25 claims 33.95330 with DQI `a2171054`, 304,329,311,438.92 at the default salt, 0.059% below ours. That is the same size as `e00da566`'s gain and within shot-failure noise, so it is not a candidate.
