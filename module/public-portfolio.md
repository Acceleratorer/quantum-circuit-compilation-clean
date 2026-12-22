# Rebuilding the public portfolio

> **Original public loaders are benchmarks only.** [Exp-193](../experiments/exp-193/README.md) found that 14 public chemistry loaders pass sequential verification but disagree with the documented XOR on other target words. Use the replacement below for full XOR behavior.

## Full XOR replacement

Start with the exp-175, M15 and V11 source files described below, then replay exp-188. Exp-204 reconstructs 14 loaders and retains the original loader zero after symbolic checks. Exp-205 replaces five of those reconstructions. Exp-206 updates ten masked loaders. Exp-207 encodes the low controls of four larger loaders and checks all 15 again. The committed manifest binds them to the official report. Use Python 3.12, SciPy 1.18.1 and kickmix 1.0.0.

```powershell
$py = ".venv/Scripts/python.exe"
& $py -I experiments/exp-175/restore.py
& $py -I experiments/exp-182/restore.py
& $py -I experiments/exp-183/restore.py
& $py -I experiments/exp-188/build.py --replay
& $py -I experiments/exp-204/build.py
& $py -I experiments/exp-205/build.py
& $py -I experiments/exp-206/build.py
& $py -I experiments/exp-207/build.py
& $py -I data/verifiers/dfthcsos/verify.py experiments/exp-207/out/dfthcsos
& $py -I src/tools/package.py experiments/exp-207/package.json --manifest experiments/exp-207/out/rebuilt.json --expect-sha256 9bf7606ef265539dca1726c7e4509c8e8f18e36368fbc992a0c88aa07228255c
& $py -I src/tools/portfolio_receipt.py experiments/exp-207/receipt.json
```

## Historical reference

[Exp-175](../experiments/exp-175/README.md) pins 18 files. Its [package map](../experiments/exp-175/package.json) gives each local path and SHA-256. Keep the Kaggle CLI authenticated and use the repository Python 3.12 environment with kickmix 1.0.0 and NumPy.

## Sources

The [Apache public picks dataset](https://www.kaggle.com/datasets/manwithacat/vqcc-apache-public-picks) supplies the compiled files. Preserve attribution and review competition rules before reuse.

| Component | Author and source | Dataset member |
|---|---|---|
| Inverse | [Atakan Aldemir V6](https://www.kaggle.com/code/atakanaldemir/qcc-one-borrowed-qubit-17-adders) | `circuits/invsqrt/5091a7c4db40.kmb` |
| DQI | [Youich Wada](https://www.kaggle.com/code/youichwada/vqcc-33-64372-two-window-dqi-coset-dfthc) | `circuits/dqi/52c16613d889.kmb` |
| 15 angle loaders | [maoxin123](https://www.kaggle.com/code/maoxin123/qcc-33-632-3-220-ccx-chemistry-loader) | `circuits/chemistry/8ab213a7a8ea/angle_k_*.kmb` |
| Factorization | [Moran Zavdi](https://www.kaggle.com/code/moranzavdi/vqcc-33-66603-public-lb-carry-reuse-explained) | `circuits/chemistry/7a7c8759f5ae/submission.npz` |

## Rebuild on Windows

Run from the repo root. The first command downloads only missing members. It stops on any mismatch. The packager writes a local ZIP and a scratch manifest. The final command checks the archive against the committed manifest and receipts.

```powershell
$py = ".venv/Scripts/python.exe"
$exp = "experiments/exp-175"
& $py -I "$exp/restore.py"
& $py -I src/tools/package.py "$exp/package.json" --manifest "$exp/out/rebuilt.json" --expect-sha256 7bd28ff27ce47cc73a2e8cd992d1df0c779150ac07e8f9cc0dce68bb35ae8caa
& $py -I src/tools/portfolio_receipt.py "$exp/receipt.json"
```

ZIP compression can vary across zlib versions. The recorded build used Python 3.12.10 and zlib 1.3.1. Inspect individual file digests before attributing a mismatch to compression.

## Independent checks

Download the [official competition verifiers](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/data) into `data/verifiers`. The two commands below use the default schedule, salt and seed derivation. The unchanged DQI was checked in [exp-171](../experiments/exp-171/README.md).

```powershell
& $py -I data/verifiers/invsqrt/verify_submission_invsqrt.py tmp/v6.kmb
& $py -I data/verifiers/dfthcsos/verify.py tmp/portfolio_verify/dfthcsos
```

The chemistry digest is computed over the 15 KMB streams in numeric order and the U, W, H2_I, H1_I, Hsym_lower and tree_edges NPY entries. The NPZ file hash alone cannot bind the loader circuits. The receipt tool checks all member hashes as well as this composite digest. It performs no submission.

## V11 and M15 upgrade

Start with the exp-175 restore step above. The [R24 and M15 sources](../experiments/exp-182/README.md) and [V11 sources](../experiments/exp-183/README.md) describe the additional public artifacts. The notebook restore reads the pinned payload without executing cells. To rebuild against committed receipts, run from the repository root.

```powershell
$py = ".venv/Scripts/python.exe"
& $py -I experiments/exp-182/restore.py
& $py -I experiments/exp-183/restore.py
& $py -I src/tools/package.py experiments/exp-183/package.json --manifest experiments/exp-183/out/rebuilt.json --expect-sha256 8fe43b3df9c1891aac497d6ace6c77ac9e1af7d02cf6c607309c94565b0e9ab3
& $py -I src/tools/portfolio_receipt.py experiments/exp-183/receipt.json
```

To independently rerun the long checks, use the default verifier commands in each experiment. The restartable DQI dispatcher stores batches under tmp/dqi-checkpoints keyed by circuit, verifier and runtime versions. Use a single writer per key. Use the original verifier directly for a fresh run independent of local cache.

## Complemented V11 upgrade

With the exp-183 sources restored and the official verifier installed, replay the [exp-188 fitted angles](../experiments/exp-188/fit.json). Replay checks the KMB digest before replacing the local candidate. The verifier command repeats the long full-domain test. Assembly uses the committed reports.

```powershell
$py = ".venv/Scripts/python.exe"
& $py -I experiments/exp-188/build.py --replay
& $py -I data/verifiers/invsqrt/verify_submission_invsqrt.py experiments/exp-188/out/invsqrt.kmb
& $py -I src/tools/package.py experiments/exp-188/package.json --manifest experiments/exp-188/out/rebuilt.json --expect-sha256 2afbdfd2df59c3c4c8446c569dfd2aa0421c1253ddd28b7592a0240acbc32e99
& $py -I src/tools/portfolio_receipt.py experiments/exp-188/receipt.json
```
