# Exp-394 — native degree-one two-payload half-Bézout toy

## Exact semantics

This is a GF(2¹²) degree-one analogue of the #246 coordinate change, not its degree-17 implementation. Let

```text
D(X) = A(X)^2 + X B(X)^2
A(X) = a0 + a1 X,  B(X) = b0 + X
N(X) = P0(X)^2 + X P1(X)^2
P0(X) = p0 + p1 X,  P1(X) = p2
rho = A(b0) = a0 + a1*b0
```

The three stored words of `D` are `(a0², b0², a1²)`; the leading coefficient of `D` is implicit. The three stored words of `N` are `(p0², p2², p1²)`. Since `B` is linear, `gcd(A,B)=1` exactly when `rho != 0`.

For valid `D`, the map is

```text
H = (q0,T,U) = (p1, p2/rho, (p0 + b0*p1)/rho)
```

Its inverse is `p1=q0`, `p2=rho*T`, `p0=rho*U+b0*q0`, followed by squaring into the `N` representation. For `rho=0`, both directions leave `N` unchanged, giving an explicit identity extension.

## Native circuit result

The circuit roots `D` in place, computes the shared `rho` and inverse once, conditionally roots and permutes the three `N` words, applies both payload updates using the same inverse, and clears the inverse with the phase-aware field helper. It then erases the validity flag and `rho` and restores `D`. The inverse circuit reverses those operations.

The simulator checked 96 deterministic GF(2¹²) inputs: 90 valid locators and 6 invalid locators. Forward and inverse matched the exact classical model; encode followed by decode restored all input bits. All three circuits had clean scratch and zero phase flips.

| Circuit | Q | Extra over 72 data qubits | Paid Toffolis |
| --- | ---: | ---: | ---: |
| Encode | 115 | 43 | 711 |
| Inverse | 115 | 43 | 639 |
| Encode then inverse | 115 | 43 | 1,350 |

The standalone result is in [`result.json`](result.json). Reproduce from `tmp/github_publish`:

The generated `.kmb` files are ignored by the repository's global KMB rule; rerunning the script recreates them, and `result.json` records their SHA-256 hashes.

```powershell
..\..\.venv\Scripts\python.exe experiments\exp-394-dnh-linear-payload-toy\dnh_toy.py
```

The script writes the KMB files and refreshes the receipt beside this README.

## Gate

For the full 70-word interface, the Q=900 cap leaves 60 workspace qubits beyond 840 data bits; this toy uses 43 beyond its 72 data bits. The current full-degree target budgets about 70,660 mean Toffolis per prefix direction. The toy’s 711T result validates only the degree-one controlled two-payload schedule. It does not estimate scaling to degree 17, implement the fused Dialog trace, construct `S↔(D,H)`, or establish a full DQI score improvement.
