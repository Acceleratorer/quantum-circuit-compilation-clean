# Exp-393: four-symbol BM state oracle and a Q=78 division primitive

This experiment has two distinct results: an exact four-symbol BM-state oracle that is still too wide, and a scalar GF(2^12) division schedule that fits the 78-qubit prefix-plus-state budget. The division schedule is a primitive only; it is not yet composed into the complete BM encoder.

## BM-state partition

Let the prefix be `(S0,S1,S2,S3)`. The exact state model has seven cases:

| Condition | `(L, shift)` | State fields |
| --- | --- | --- |
| `S0=0, S1=0, S2=0, S3=0` | `(0,5)` | all coefficients are zero; `last=1` |
| `S0=0, S1=0, S2=0, S3!=0` | `(4,1)` | `C4=S3`, `last=S3` |
| `S0=0, S1=0, S2!=0` | `(3,2)` | `C3=S2`, `last=S2` |
| `S0=0, S1!=0` | `(2,3)` | `C1=S1`, `last=S1` |
| `S0!=0, d2=0, d3=0` | `(1,4)` | `r=S1/S0`, `C1=r`, `last=S0` |
| `S0!=0, d2=0, d3!=0` | `(3,1)` | `r=S1/S0`, `C1=r`, `C3=d3/S0`, `last=d3` |
| `S0!=0, d2!=0` | `(2,2)` | `r=S1/S0`, `q=d2/S0`, `alpha=d3/d2`, `C1=r+alpha`, `C2=q+alpha*r`, `last=d2` |

The shared values are

```text
r  = S1 / S0
d2 = S2 + r*S1
d3 = S3 + r*S2 + (d2/S0)*S1
```

`r`, `d2/S0`, and `d3/d2` are only evaluated in branches where their denominators are nonzero. For the `S0=0` cases, the state is decided from the first nonzero symbol.

## Exact state oracle baseline

`state_oracle.py` compiles the 48-bit prefix to the packed 78-bit state, the inverse state map, and a roundtrip. The prefix and output state are separate live registers, so this baseline is not the intended in-place code.

The checked receipt is [`result.json`](result.json). It reports:

- Exhaustive GF(4) prefix/model checks: 256 cases, embedded in GF(2^12) with root 70.
- 64 deterministic GF(2^12) prefixes.
- Oracle, inverse, and roundtrip match; scratch is clean and phase flips are zero.
- Roundtrip peak: **Q=520**, which misses the Q=78 target by 442 qubits.

Those checks validate the implemented samples and the exhaustive GF(4) image; they are not a proof of full-field injectivity.

## Scalar division schedule

`division_schedule.py` measures `(x,y) -> (x/y,y)` for `y != 0` with four 12-bit prefix words and exactly 30 extra qubits. It uses the streamed in-place inverse on `y`, multiplies `x` by the reciprocal into a temporary field word, swaps the product into `x`, measures and releases the old `x`, reverses the inverse on `y`, and phase-erases the old `x` from the quotient and restored denominator.

The checked receipt is [`division_schedule.json`](division_schedule.json):

- The measured KMB peaks at **Q=70** (48 prefix bits + 22 borrowed workspace wires). Eight more added wires are withheld from the divider for other live state, giving a full layout budget of **Q=78**.
- 180 static paid Toffolis; 11,520 total over 64 deterministic samples.
- All outputs match classical GF(2^12) division; all 30 added wires are clean and there are zero phase flips.
- The denominator-zero case is outside the primitive's valid domain.

This confirms one nonzero field-division step can fit the added-wire budget. It does not yet prove that the case flags, intermediate values, cleanup, and all seven branches can be scheduled together in 30 added wires.

## Adjacent zero-branch check

`branch_controlled_division.py` adds a real branch update around the same divider. It computes `z=[S0=0]`, XORs `z` into one output state bit, and uncomputes the zero flag and its 11-wire ladder. It then divides `S1` by `S0`. For the zero-denominator branch it restricts the input to `S1=0`, so the division subroutine's valid zero case remains reversible; the output bit records which branch was taken.

The receipt is [`branch_controlled_division.json`](branch_controlled_division.json):

- **Q=78**, including the branch output bit.
- 224 static paid Toffolis; 14,336 total over 64 samples.
- 30 zero-denominator cases with zero numerator and 34 nonzero-denominator cases.
- All input outputs and the branch bit match the classical map; all other added wires are clean and phase flips are zero.

This is still below a BM-state encoder: it covers one zero/nonzero branch bit, not the seven BM cases or their packed coefficient outputs.

## All-domain guarded ratio and first obstruction

`guarded_ratio_obstruction.py` attempts a BM-derived first ratio stage without restricting the prefix domain. It computes `z=[S0=0]`; on that branch it conditionally swaps `S1` into a 12-bit payload, so the numerator becomes zero and the later division is defined. On `S0!=0`, it leaves the payload clear and computes `S1/S0`. The zero flag and its ladder are uncomputed before division.

The Q=78 attempt leaves **18** added wires for division after reserving the 12-bit exceptional payload. The validated divider needs **22** at peak, so this schedule misses by **4 qubits**: the direct reference peaks at **Q=82**. That reference passes 64 unrestricted GF(2^12) samples, including zero `S0`; all 22 division-workspace wires return clean and phase flips are zero. It costs 236 static paid Toffolis (15,104 across the sample batch).

This is the first obstruction for the straightforward preserved-payload schedule, not a proof that every Q=78 encoder is impossible. The next experiment removes this gap by swapping the denominator register with the numerator on the zero branch and retaining one branch bit.

### Branch-swapped ratio at Q=78

`guarded_ratio_q78.py` handles every `(S0,S1)` pair without a 12-bit payload. It computes `z=[S0=0]`; if `z=1`, it swaps `S0` and `S1`, leaving numerator zero and placing the old `S1` in the denominator register. It records `z` in one output bit, clears the temporary flag, then divides. The output pair plus branch bit is reversible for both zero and nonzero denominators.

The receipt is [`guarded_ratio_q78.json`](guarded_ratio_q78.json): **Q=78**, 214 static paid Toffolis, 64 samples including `S0=0` with nonzero `S1`, clean nonstate wires, zero phase flips, and a sampled inverse roundtrip.

### Four-symbol pivot-ratio code at Q=78

`pivot_ratio_code_q78.py` applies that guarded ratio three times, normalizing all four symbols by the first nonzero symbol. Its code is the pivot value, each later symbol divided by the pivot, and three bits locating the first nonzero symbol. The all-zero input has flags `111` and zero pivot. This gives an all-domain reversible code within Q=78 and preserves all 48 bits of information.

The receipt is [`pivot_ratio_code_q78.json`](pivot_ratio_code_q78.json): **Q=78**, 642 static paid Toffolis, 64 GF(2^12) samples including each pivot position and the all-zero case, sampled decode roundtrip, clean nonstate wires, and zero phase flips. This code is a useful reversible intermediate; it is not the complete BM state.

## Single-branch pivot-to-BM rewrites

Exp-393, Exp-400, and Exp-401 now cover all seven BM cases with separate branch-domain circuits. Each starts from the Q=78 pivot-ratio code, but the circuits are not yet composed into one full-state map.

| Branch | Peak Q | Static T | Selected checks | Receipt |
| --- | ---: | ---: | ---: | --- |
| p=0, q=0, w=0 | 78 | 803 | 14 | [receipt](pivot_state_p0_q0w0.json) |
| p=0, q=0, w!=0 (direct) | 97 | 1,630 | 36 | [receipt](pivot_state_p0_q0wnz.json) |
| p=0, q=0, w!=0 (streamed inverse) | 78 | 1,681 | 36 | [Exp-400 receipt](pivot_state_p0_q0wnz_exp400.json) |
| p=0, q!=0 (branch domain) | 78 | 1,308 | 64 | [Exp-401 receipt](../exp-401-p0-qnonzero/result.json) |
| p=1 | 78 | 719 | 50 | [receipt](pivot_state_p1.json) |
| p=2 | 78 | 684 | 13 | [receipt](pivot_state_p2.json) |
| p=3 | 78 | 717 | 4 | [receipt](pivot_state_p3.json) |
| p=4 | 78 | 693 | 2 | [receipt](pivot_state_p4.json) |

The hybrid branch receipts cover the 256 embedded GF(4) prefixes and 512 deterministic GF(2^12) prefixes, with clean temporary wires and zero phase flips; the direct Q=97 run is retained as the width comparison. Exp-401 separately checks 64 p=0,q!=0 cases and makes no identity-extension claim outside that branch. The direct p=0,q=0,w!=0 circuit peaks at Q=97, while Exp-400 fits the same branch at Q=78 with a streamed inverse. The seven branch circuits still need a reversible composition into one complete encoder.

## Reproduce

```powershell
.\.venv\Scripts\python.exe experiments\exp-393-dqi-state-oracle\pivot_state_p0_q0wnz_exp400.py
.\.venv\Scripts\python.exe experiments\exp-401-p0-qnonzero\p0_qnonzero_branch.py
.\.venv\Scripts\python.exe experiments\exp-393-dqi-state-oracle\pivot_state_p4.py
.\.venv\Scripts\python.exe experiments\exp-393-dqi-state-oracle\pivot_state_p3.py
.\.venv\Scripts\python.exe experiments\exp-393-dqi-state-oracle\pivot_state_p2.py
.\.venv\Scripts\python.exe experiments\exp-393-dqi-state-oracle\pivot_state_p1.py
.\.venv\Scripts\python.exe experiments\exp-393-dqi-state-oracle\pivot_state_p0_q0wnz.py
.\.venv\Scripts\python.exe experiments\exp-393-dqi-state-oracle\pivot_state_p0_q0w0.py
.\.venv\Scripts\python.exe experiments\exp-393-dqi-state-oracle\state_oracle.py
.\.venv\Scripts\python.exe experiments\exp-393-dqi-state-oracle\division_schedule.py
.\.venv\Scripts\python.exe experiments\exp-393-dqi-state-oracle\branch_controlled_division.py
.\.venv\Scripts\python.exe experiments\exp-393-dqi-state-oracle\guarded_ratio_obstruction.py
.\.venv\Scripts\python.exe experiments\exp-393-dqi-state-oracle\guarded_ratio_q78.py
.\.venv\Scripts\python.exe experiments\exp-393-dqi-state-oracle\pivot_ratio_code_q78.py
```

Each script writes its KMB artifact and JSON receipt beside itself.
