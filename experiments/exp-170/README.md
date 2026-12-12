# exp-170 — Thomas v55 multi-salt DQI stability screen

## Question

Does the Thomas v55 DQI artifact remain zero-failure under the fixed salt panel before it is used in the best hybrid archive?

## Method

Run the unchanged official DQI verifier for 102,400 shots with salts `''`, `sweep-0`, `sweep-1`, and `sweep-2`. The four independent runs were executed in parallel and recorded in [`evals/2026-12-12-exp170-thomas55-salt-screen.json`](../../evals/2026-12-12-exp170-thomas55-salt-screen.json).

## Result

The default salt, `sweep-1`, and `sweep-2` had zero value and phase errors. `sweep-0` had one value error, so the candidate fails the stability gate and was not submitted. Its default-salt DQI score was `305023072923.3681`, with a local projected hybrid GM of about `33.63194018497765`, already slightly below the retained `33.63199` champion.

## Decision

`closed_no_go_salt_failure`. Keep exp-166 Kaliden chemistry archive as the submission fallback.

After the quota reset, the fallback archive was submitted as Kaggle ref `59724935`. The initial API status was `PENDING`; its terminal score is recorded when Kaggle completes evaluation.
