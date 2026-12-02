---
id: exp-135
title: Audit Zongaobian signed-digit BM/Psi QROM archive
task: dqi
date: 2026-12-03
status: closed_no_go_dqi_gate
result: public archive passes the official DQI verifier, but its 883-qubit circuit is 68.93% above the current rank-1 DQI gate
tests: tests/test_exp135_zonga_public_archive.py
---

# exp-135 — Zongaobian signed-digit BM/Psi QROM archive

## Finding

Kaggle kernel `zongaobian/quantum-circuits-signed-digits-bm-psi-qrom` exports
an 18-member archive from its public dataset. The notebook is an exporter: its
manifest says the circuits were prevalidated elsewhere and that no scientific
verifier or native circuit parser was rerun in the notebook. We extracted its
`dqi.kmb` and ran the competition's unmodified official verifier locally.

The verifier passed 4,096 shots with zero value or phase errors. The circuit is
883 qubits and has mean Toffoli count `468,081.8425292969`. At the conservative
zero-error repetition factor `1.1912604648115832`, the DQI cost is
`434,760,350,875.70703`, versus the current rank-1 gate
`257,362,135,701.191`. Even the unpenalized `Q²T` cost is `364,958,263,719.82495`,
already above the gate.

This is a useful verifier and provenance benchmark, but it cannot be a Top-1
candidate. It is also not source-owned by this repository, so no submission
was made.

## Evidence

| Item | Value |
|---|---:|
| Archive SHA-256 | `d2dfbf888b9132303b707f639ebb189a03fac85f27d8a7ab287049023c80ae05` |
| DQI member SHA-256 | `80897db7042fee6354f05b4edd6199e6e32530b7e8dd38758f660cc56bc32b78` |
| DQI qubits | 883 |
| Mean Toffolis | 468,081.8425292969 |
| Official shots | 4,096 |
| Value / phase errors | 0 / 0 |
| Official short-run status | PASS |
| Conservative DQI cost | 434,760,350,875.70703 |
| Gate excess | 68.9294% |

Verifier command:

```powershell
$env:PYTHONPATH = ".venv/Lib/site-packages"
python tmp/competition_data_20261203/verifiers/dqi/verify_submission_dqi.py `
  tmp/zonga_extract/dqi.kmb --num-shots 4096 --batch-size 256 `
  --max-workers 2 --log2-delta -1
```

The 4,096-shot run uses `log2_delta=-1` for a practical local audit. The gate
comparison above uses the standard zero-error competition repetition factor;
the unpenalized lower bound already rejects the circuit.

## Decision

`CLOSED_NO_GO_DQI_GATE`. Do not package or submit this archive. Keep it as a
public benchmark while searching for a source-owned DQI below the gate.
