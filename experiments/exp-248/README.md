# Exp-248 — 18×63×23 Chemistry feasibility and loader-capacity screen

This tests a smaller regrouping than exp-245's 22×63×19. Split each of the nine original groups into two 63-leaf groups with rank cap 23, using the existing coefficient-overlap clustering and nonoverlapping coverage selection. It retains 1,134 distinct source leaves. There are 1,210 angle-table rows, compared with 1,462 for the 22-group fit.

```text
python ../exp-228/regroup.py submission.zip verifiers/dfthcsos fit.npz coverage 18,63,23
python ../exp-228/audit.py submission.zip verifiers/dfthcsos fit.npz
python profile.py submission.zip verifiers/dfthcsos KIT fit.npz exp228_cover.npz exp246_row_scaled/quantized.npz profile
```

Use exp-208 and two OpenBLAS threads. The existing fitter now accepts an optional shape (18–27 groups, at most 63 bases), saves the column count, and otherwise keeps its original 22×63×19 defaults. The shared grouped-weight loader and official-audit wrapper infer the saved column count, retaining 19 as the fallback for old files. The [profile](../../evals/2026-12-21-exp248/profile.json) independently reconstructs both the legacy initialization's 644.416603 mHa residual and the new 748.399272 mHa residual, checking compatibility with legacy files that have no column metadata.

After [100 covariance sweeps](../../evals/2026-12-21-exp248/fit.json), error is **748.399272242 mHa**. The [official word audit](../../evals/2026-12-21-exp248/audit.json) matches it independently. The selected-dyad span floor is **18.084624695 mHa**, below the 20 mHa gate, so that necessary bound does not exclude a better fit. It does not establish feasibility under the group/rank constraints. Current coefficients fail accuracy. Offsets and effective normalization are deliberately unoptimized.

The profile checks the unmodified public ThemBones compiler through BLTC (source SHA `b183352b347455bd121c2e3cd5587f72b82ebfb1c94b0ccce494c5c16465f04f`, Apache-2.0, credited to team ThemBones). Both score-ordered and source-index-sorted 18-group tables fit its four- and five-low-bit cache splits at slot zero. The source-index permutation, applied to both vectors and weights, preserves the direct residual. Both slot-zero compilations use **299 Toffolis, 125 qubits**, and pass exact replay in both directions including phase/scratch checks. No whole loader family is built or priced from this one-slot result.

The rounded 22-group table from exp-246 fails this compiler's four-low-bit split at slot zero: **84 high monomials need 82 available slots**. Five low bits fit. This is a limitation of that compiler/configuration, not an inherent lower bound on the quantum task.

The resource-price survey assumes the retained lambda_eff 46.862140967 and an unconstructed 3,220-Toffoli loader family. Under those assumptions 18×63×23 projects aggregate score 35.84885, compared with the recorded leader 36.97325. It would need at most 2,727 loader Toffolis per pass at that same normalization to lead. These are conditional budgets, not scores of the failed fit. No candidate submission is produced; grouped matrices, initializers and circuits remain outside Git.
