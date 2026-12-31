---
id: exp-360
title: Public Bezout-Schur DQI gate against the pinned generator
task: dqi
status: closed_no_direct_port
date: 2026-12-31
result: The public v16 circuit reports 29 fewer static Toffolis but retains a 305.012B default-salt cost, about 45.6% above the 209.510B tie gate; the pinned source already uses a Bezout lookahead.
---

# Exp-360 — public Bezout-Schur gate

## Manifest evidence

The local Apache-circuit manifest records LightningV08's public
[Bezout-Schur + 5-Word QROM v16](https://www.kaggle.com/code/lightningv08/bezout-schur-5-word-qrom)
as Q=900 with DQI hash
`7bfa5695b5829c31d1b16bd0d6a098b5c28139ced9e386c85ef0e2a5852581c0`. It
reports a default-salt local official-verifier zero-failure cost of
305,012,153,052.13837 and 318,962 → 318,933 static Toffolis, a 29-gate
reduction. The 48-draw reliability fields are unavailable.

The source evidence is the row in
`workspace tmp/apache_latest_20261230/manifest.csv`, SHA-256
`e962ee85c3c35b35cdf0952566e70e7392785f3b5dbe3671b12e01c395ebe561`. The
manifest records Apache-2.0. The underlying notebook and verifier report are
not present in the shared workspace; the Kaggle pull returned 404, so no
notebook code was copied.

## Applicability and score gate

The pinned Q=897 decoder already clones a Bezout lookahead from
`exp/safe_scalar/converter.py` through `final_decoder/conversion.py`. The
public manifest does not establish that its narrower-Schur work transfers to
the pinned 17 two-head groups plus tail. Its reported 29 static gates are not
a measured reduction in the pinned generator's mean-T verifier metric.

Against the current fixed-other-components DQI tie target of
209,509,770,243.62, the manifest's 305,012,153,052.13837 default-salt cost is
45.58% higher and would need a further 31.31% reduction. A default-salt result
does not establish multi-draw reliability.

Close the direct port. Reopen only with a source-level narrower-Schur
derivation for the pinned layout and a full-width phase/cleanup/resource gate
near or below 217,126 mean Toffolis at Q=900, followed by salt validation.
No source change, build, official verifier, or submission was made.

See the [structured receipt](../../evals/2026-12-31-exp360-bezout-schur-public-gate.json)
and [run log](../../log/2026-12-31-exp360-bezout-schur-public-gate.md).
