---
id: exp-f200
title: Reduce correction rank with low indicator control changes
task: dfthcsos
status: done
result: 3801 CCX per pass, local GM 32.86889, all checks passed.
date: 2026-12-23
---

## Hypothesis

For the ten exp-f198 masked loaders, adding a low indicator to either control of an output product changes only one slice. These changes can remove independent directions from the correction.

## Prediction

Expect at least 14 fewer CCX per pass than 3824 at Q405 and local GM above 32.85. Reject any change failing the phase, full XOR or official checks.

## Method

Use deterministic GF(2) elimination to find output parity constraints satisfiable by control changes while preserving the existing null space. Include free linear changes along the slice indicator and retained masked functions. Factor the remaining error as in exp-f198. Reuse exp-f198 checks and assembly. Run the isolated default chemistry verifier on any improved candidate.

## Results and conclusion

The prediction held. Exp-f198 used 3,824 CCX per pass. The new schedule uses 3,801. [Chemistry](verifier.log) passed with Q405, 78,016 shots and cost 266,163,564.32. [Local GM](results.json) rose from 32.83303 to 32.86889. No submission.

The control changes multiply to an extra low indicator when both controls change. Reducing modulo the free linear outputs makes that term vanish in the solve. The generator then evaluates the exact product including this term and emits its linear correction. Seed 200 selects up to four simultaneous parity constraints. This is a heuristic.

Follow the [restore and verification guide](../../module/public-portfolio.md). Sources include Maoxin123 chemistry and M15, Moran Zavdi factors and the exp-f188 refit. The [symbolic checker](../exp-f198/certify.py) and alternate probes passed for all 15 loaders.

## Status

2026-12-23 complete. Rebuilt all members with matching hashes.
