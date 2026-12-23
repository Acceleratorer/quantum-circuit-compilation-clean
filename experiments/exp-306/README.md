# Exp-306: Newly published benign InvSqrt artifacts

Two public notebook outputs were selectively screened after the December 22 afternoon refresh:

| Source | Last-run metadata UTC | InvSqrt hash prefix | Static Toffolis | All-x one-shot cost |
|---|---|---|---:|---:|
| [KozyKappa](https://www.kaggle.com/code/kozykappa/vqcc-q33-delayed-phase-lean-chemistry) | 14:11:14 | bf15b42d | 1544 | 59267.161033771314 |
| [sssskilo V11](https://www.kaggle.com/code/wellkilo/lb-33-82498-vqcc-v11-inverse-square-root) | 13:55:19 | 3366a5da | 1744 | 59181.78417783096 |

Both have 36 qubits and independently PASS all 3,133,452 legal inputs at one shot each. Both also PASS two limited-domain 64-shot checks (1,254,400 shots each), default salt and `exp306-independent`. The higher static Toffoli count does not imply higher measured dynamic cost. V11 is the better candidate in these completed checks. All observed error/tolerance maxima are 0.9998116893350331 at x=27.

These are neither full-domain 64-shot receipts nor Kaggle scores. Titles and source portfolio claims are not adopted as our result. Only `invsqrt.kmb` was read from each archive; other family algorithms and notebook algorithm cells were not inspected or executed. Notebook metadata, short licensing Markdown lines and exact license string literals were separately screened without executing code; no explicit license declaration was found by those narrow checks. No new archive or submission is produced by this experiment. Candidate provenance/reuse status must be recorded explicitly before integration.

The [evaluation folder](../../evals/2026-12-22-exp306/) contains source URLs, exact archive/circuit hashes and completed native receipts. Exp-307 adds interruption-safe scheduling for subsequent full verification. The retained confirmed Kaggle score remains 33.68499 until an actual server result supersedes it.
