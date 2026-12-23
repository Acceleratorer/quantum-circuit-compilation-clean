---
id: exp-f174
title: Full-domain verify V6 inverse and refresh public portfolio
task: invsqrt
status: done
date: 2026-12-22
result: V6 inverse 5091a7c4 passes all 3133452 inputs with batch-size 4, score 59855.325315469345. Public portfolio projection is 33.68482614.
---

# exp-f174 - Full-domain verify V6 inverse and refresh public portfolio

## Hypothesis

The V6 inverse circuit from the public Kozykappa/Atakan lineage improves the retained inverse when evaluated over the exact full domain.

## Method

Ran the official inverse-square-root verifier using one shot per input, batch-size 4, and the complete default domain x=1 through 3,133,452. This avoids the earlier batch-size 256 truncation of the final twelve inputs.

## Results

The V6 inverse passed all 3,133,452 shots with SHA-256 `5091a7c4db40bbcc553773503e8f5bab0498a99d95124fd73b14287022051883`, Q=36, mean Toffoli count `1425.6818330071756`, 33 rotations, and score `59855.325315469345`.

Combining the verified V6 inverse, DQI `52c16613d889` from exp-f171, and chemistry family `7a7c8759f5ae` from exp-f169 gives projected geometric mean **33.684826143658164**.

## Conclusion

The hypothesis held. V6 is the best verified public inverse in this repository. It remains a borrowed public circuit and the portfolio is below the public Top-1 snapshot. The result is useful as a stronger reference point for source-owned work.

## Status

2026-12-22: full-domain verification complete. No submission made.
