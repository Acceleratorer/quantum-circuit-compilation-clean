# Exp-232 • Contract measured AND phase windows

Run with the exp-208 hybrid and Kickmix.

```
python contract.py submission.zip
python check.py submission.zip contracted.kmb
python full_compare.py submission.zip contracted.kmb
python test_phases.py
python phase_screen.py submission.zip contracted.kmb
```

The detector finds one-CCX windows ending after a single measurement and the last use of its outcome. Between those boundaries only affine basis operations, Boolean phase gates and inversions of that outcome are allowed. No earlier use of the measurement outcome inside the window is allowed. A conservative zero analysis requires the temporary wire to be zero before the initial CCX. Conditional or nested measurement resets cannot establish that invariant.

For the active branch, propagate exact Boolean polynomials for all quantum wires and the measurement outcome. An HMR contributes the measured polynomial times its random outcome to phase. Reject windows whose final data or phase still depends on that outcome, whose measured temporary is not zero, or whose data map cannot be synthesized with one product. For accepted windows the affine part is invertible and the pulled-back nonlinear direction leaves both controls unchanged. Conjugate a single CCX by CNOT fanout and then apply the affine map. Emit any remaining Boolean phase before the data map.

Of 26 detected windows, five fail the conservative zero check and two retain outcome dependence. Nineteen contract successfully and keep one Toffoli-like gate each. Nine use q35 as the original temporary. The rebuilt circuit has 113 fewer KMX instructions and 19 fewer HMR operations. Reset-only reallocation from exp-230 still gives 36 qubits and 958 scratch lifetimes. The generated binary remains outside Git and its hash is in the [build record](../../evals/2026-12-20-exp232/check.json).

Every accepted window agrees in basis outputs and phase on 256 random assignments to its 35 independent input wires, with its temporary initialized to zero. The [full comparison](../../evals/2026-12-20-exp232/full.json) also agrees on 16,384 shots, including 64 repeats per input from 1 through 64. Input x is restored and scratch is zero. Full-circuit executed Toffoli counts differ because removing measurements shifts subsequent random draws. The replacement gate count is unchanged locally, so these fluctuations are not a structural cost saving.

The phase-folding pass pulls Boolean phases through unconditional affine windows, stopping at state-changing conditions and measurements. It replaces a block only when the number of cubic monomials is below its unconditional CCZ count. Conditional CCZ blocks are retained. Exhaustive four-bit tests exercise cubic cancellation, affine shifts and constant phase. No further reduction was found in either full circuit. See the [phase screen](../../evals/2026-12-20-exp232/phases.json).

These are symbolic rewrites with sampled implementation checks. The full official accuracy run was not repeated and no new submission was made because qubit count, local Toffoli count and non-Clifford rotations have no demonstrated improvement.
