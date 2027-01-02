# Exp-450 · Phase-correction selector

The public [varianceofx kernel](https://www.kaggle.com/code/varianceofx/eight-choices-for-one-phase-correction) replaces only the DQI circuit in the V40 archive. Its notebook title is “Twelve choices for one phase correction” and it extends Atakan Aldemir's V10 selector; upstream credits and the V40 base are retained.

## Candidate comparison

The candidate archive SHA-256 is `6c94761ac647a423929981191c30cb423c4e835822307be49b0bab3e999f76ef`. All 17 non-DQI member hashes match V40 exactly. The DQI hash changes from `e6f6c45a…` to `fd89f5dc…`; the candidate remains at 900 qubits.

The public notebook source was downloaded and pinned at SHA-256 `fc39ef3cdd5228f993fb7fa85e7e0ec5115a10236393e0a09282307530d2d504`. Its twelve-coordinate selector prunes comparisons that touch the first 70 assumed-zero padding lanes. The notebook reports 7.30 fewer Toffolis per shot on 4,096 development masks, counting 11 Toffolis per skipped check. This is a small selector-only saving; it does not establish a large DQI reduction.

The kernel ran the unmodified DQI verifier on 102,400 default shots. It reports PASS, zero value errors, zero phase errors, mean 315,286.108457 Toffolis, and score cost 304,226,179,648.4182. Against V40's 315,295.015430 mean Toffolis, that is 8.906973 fewer and a default-panel portfolio estimate of 34.070859235 versus 34.070538402. The projected gain is 0.000320833; this is not a Kaggle leaderboard result.

## Eligibility scope

This is a public compiled-circuit derivative. Kaggle host clarification says reuse of public compiled circuits is allowed for leaderboard/medals, but cash-prize winners must provide an Apache-2.0 generator that programmatically produces every submitted circuit. This candidate is therefore a leaderboard/medal candidate only unless its full generator provenance is rebuilt and documented. See the [host clarification](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/discussion/768065) and the [discussion scan](../../literature/2027-01-02-kaggle-discussion-scan.md).

## Validation and decision

Two additional full 102,400-shot runs used the unchanged competition DQI verifier with verifier SHA-256 `f14274bc0943fb9769ddb01131be6063191a15009fe1caf1d4bdd9fd25194e65` under Python 3.13.14. `val-salt-1` passed the verifier but had one value error and zero phase errors, at cost 305,623,736,147.9561. `val-salt-2` had zero value/phase errors at cost 304,228,592,073.3592.

Across the public default panel and both local salts, mean DQI cost is 304,692,835,956.5778, above V40's 304,234,774,173.1713 reference. The mean-cost portfolio projection is 34.053456457 versus V40's 34.070538402. This candidate fails the zero-error robustness gate and the cost gate. It was rejected and not submitted.

The verifier receipts do not identify the failing shot, so the single salt-1 error cannot be attributed to the 70-lane comparison pruning. No targeted repair is supported by the available evidence.

The staged archive, default receipt, and kernel log are under the ignored local `tmp/public-kernels/varianceofx-output/` directory. The compact [receipt](../../evals/2027-01-02-exp450-varianceofx-phase-correction.json) records the pinned hashes and current validation state.
