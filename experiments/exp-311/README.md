# Exp-311: Further public InvSqrt output refresh

The SDK output-file inventory reads all pages and confirms COMPLETE worker status for four specific public notebooks. Only InvSqrt-named payloads and `submission.zip` are selected; logs, signed URLs and other family algorithms are not inspected. Exact inventory and artifact hashes are preserved in [the evaluation folder](../../evals/2026-12-22-exp311/).

| Source | Observation |
|---|---|
| [Atakan's 17-adders notebook](https://www.kaggle.com/code/atakanaldemir/qcc-one-borrowed-qubit-17-adders) | Two outputs, neither an InvSqrt-named artifact nor submission.zip; no safe matching export adopted |
| [Zikuan Qi's signed-digit rebuild](https://www.kaggle.com/code/zikuanqi/qcc-b1-signed-digit-invsqrt-12x-rebuild-verify) | New hash ee3bf648, 91 qubits, 1,584 static Toffolis; limited check PASS at 169795.31699 |
| [gatewood's Exact Lab](https://www.kaggle.com/code/gatewood/how-to-hit-33-80529-quantum-exact-lab) | New hash 8db8c8f2, 36 qubits, 1,545 static Toffolis; limited check PASS at 59285.20523 |
| [Ramprasad Atluri's audited portfolio](https://www.kaggle.com/code/ramprasadatluri/vqcc-verifier-audited-sota-portfolio) | InvSqrt hash exactly duplicates the previously checked Kozy artifact bf15b42d; simulation not repeated |

The limited checks use x=1..19,600 and 64 shots/x (1,254,400 total), with the unmodified official verifier. Both new limited costs are above V11's 59181.70701 at the same scope. Both also PASS every legal x at one shot each: signed-digit cost **173002.65919244167**, Exact Lab cost **59285.25955131682**, both above V11's **59181.78417783096**. These are not full-domain 64-shot proofs. The signed-digit circuit uses all 91 wire indices and has no simple numbering holes; no width rewrite is performed. No new submission is made from this screen and no exhaustive frontier claim is made.

`check_screen.py` binds the staged circuit identities and completed limited receipts and explicitly recognizes the duplicate. Output downloads use the Kaggle CLI `--file-pattern '^invsqrt[.]kmb$'` or `--file-pattern '^submission[.]zip$'` into separate source directories.
