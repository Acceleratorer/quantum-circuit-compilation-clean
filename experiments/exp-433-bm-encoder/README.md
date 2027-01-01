# Exp-433 — Reversible BM prefix encoder with fifth discrepancy

The encoder replaces the first four GF(4096) words with their packed
BM state. In the fused version it also XORs feedback into the fifth
word, producing the discrepancy for the next update. No measured
ancillas or classical transcript are needed.

| Circuit in either direction | Width | Paid Toffolis | Rows per direction |
| --- | ---: | ---: | ---: |
| [Four-word permutation](result.json) | 78 | 7,836 | 30,976 |
| [With fifth discrepancy](feedback.json) | 90 | 8,150 | 6,912 |
| [Placed in 70-word bank](bank.json) | 870 | 8,150 | 768 |

All panels matched both values and phase. Counts are rows, not unique
inputs. The encoder is checked directly against bm_prefix_states and
state_register. The decoder is checked on reference states. The fifth
discrepancy oracle uses the original prefix and the BM coefficients.

## Construction

The inverse circuit uses the quadratic tower of Exp-432. During inversion
the first half of the clean output temporarily holds the norm. Recursing
on six and three bits takes nine extra wires. After multiplication by
the conjugate, the norm of the output cancels the inverse norm, including
at zero. Reversing that gate sequence clears an inverse. Only X, CX,
CCX, SWAP and CSWAP are accepted before reversing the whole decoder.
This costs 1,612 more static Toffolis than the measured Exp-432 decoder.

## Fifth discrepancy

Let a,r,t,u denote the normalized pivot words before scaling. For the
(2,2) branch, S2 = C1*S1 + C2*S0 and S3 = C1*S2 + C2*S1.
Consequently the feedback C1*S3 + C2*S2 is C1^2*S2 + C2^2*S0.
Using C2=t+C1*r and last=a*(t+r^2) gives a*t^2 + last*C1^2.
The first term is available during normalization and the second at
the packed-state boundary. All additions are field XORs.

| Signature | Feedback |
| --- | --- |
| (1,4), (3,1) | a*t^2 |
| (2,2) | a*t^2 + last*C1^2 |
| (2,3) | a*t^3 |
| (3,2) | a*u^2 |
| (4,1), (0,5) | 0 |

The mapped circuit uses q0–47 for C, q48–59 for the discrepancy,
q60–839 for 65 untouched words, and q840–869 for backup, last, L and
shift. The bank check compares all 870 wires with randomized suffixes.
This leaves 30 qubits below 900 before other algorithm registers.
The packed state is still the state after four symbols. Updating C, B,
last, L and shift using the fifth discrepancy remains open. No full
DQI verification or leaderboard improvement is implied.

## Reproduce

From the repository root with the project Python environment active

~~~powershell
python experiments/exp-433-bm-encoder/encoder.py
python experiments/exp-433-bm-encoder/feedback.py
python experiments/exp-433-bm-encoder/bank.py
~~~

The scripts regenerate the ignored KMB binaries and JSON receipts.
The bank script checks the fused source hashes before relocating wires.
