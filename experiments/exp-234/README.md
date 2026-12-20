# Exp-234 • Rebatch the unchanged chemistry angle table

Run with exp-208, Kickmix, NumPy, the official data and the [BLTC kit 2.3](https://www.kaggle.com/datasets/manwithacat/bltc-kit). Let KIT be the kit's `python/bltc` directory.

```
python batches.py submission.zip KIT output
python audit.py submission.zip verifiers/dfthcsos output
python batches.py submission.zip KIT output_lb5 7 5
python audit.py submission.zip verifiers/dfthcsos output_lb5
```

This uses the Apache-2.0 ThemBones compiler vendored in the kit, credited to team ThemBones and its upstream authors. BLTC's wrapper exposes J=5. After inspecting the underlying compiler's parameterization, this experiment calls it directly with its in-memory J set to the chosen batch size. Its source file retains SHA-256 b183352b347455bd121c2e3cd5587f72b82ebfb1c94b0ccce494c5c16465f04f. Brot is seven, seed zero and effort one. Generated binaries remain outside Git.

The table and weights stay fixed. J word registers consume 7J persistent qubits, while changing the number of ANGLE circuits and the functions they load. The mixed-difference rank sum is 385 at J=5, 456 at J=4 and J=6, and 446 at J=7. These ranks are diagnostics rather than the gate count.

| J | Low address bits | Loaders | CCX per pass | Total qubits | Chemistry cost |
|---:|---:|---:|---:|---:|---:|
| Current portfolio, 5 | Published family | 15 | 3220 | 405 | 244110051.10 |
| 4 | 4 | 19 | 4472 | 398 | 286593300.58 |
| 5, open compiler control | 4 | 15 | 3612 | 405 | 258989718.34 |
| 6 | 4 | 13 | 4159 | 412 | 284588163.26 |
| 7 | 5 | 11 | 5972 | 419 | 360620769.79 |

J=7 with four low address bits failed at the first slot because it needed 69 high cache entries with space for 68. Changing to five low bits produced a complete family, at the cost listed above. This is a failure of the first split choice, with a successful fallback.

All 58 emitted loaders passed BLTC's exact replay of both directions on all 1,219 legal addresses, including symbolic measurement-phase corrections. The separate official `recover_words_from_circuits` check recovered all 75 columns exactly for every family, accepted the padding, checked scratch and phase on its default repeated shots, and reproduced the total Toffoli counts. Official `resource_costs` confirmed the qubit counts. Since the recovered table is identical, the measured parent lambda_eff 46.86214172781673 applies without refitting Hamiltonian coefficients.

See [four-bit compilation](../../evals/2026-12-20-exp234/summary.json), [official audits](../../evals/2026-12-20-exp234/audit.json), the [five-bit fallback](../../evals/2026-12-20-exp234/fallback.json) and its [audit](../../evals/2026-12-20-exp234/fallback_audit.json). These measurements cover one compiler, seed and effort level. Other compilers, table representations and schedules remain open. No submission was made.
