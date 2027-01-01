# Exp-434 — Reversible fifth and sixth BM updates

The 70-word bank now reaches the full state after six symbols in either
direction. The three serialized variants each use 898 qubits and no
classical bits. Each cost below is cumulative for one direction.

| Output | Paid Toffolis | Rows per direction |
| --- | ---: | ---: |
| [State after five](result.json) | 9,611 | 8,704 |
| [State after five plus sixth discrepancy](sixth_result.json) | 10,229 | 8,704 |
| [State after six](state6_result.json) | 12,132 | 15,360 |

The fifth update adds 1,461 to Exp-433. Fusing the sixth discrepancy
adds 618 across two stages. The sixth update adds 1,903. A forward
and reverse traversal of the six-symbol version costs 24,264 before
any later recurrence steps or phase oracle. A full DQI score cannot
be inferred by extrapolating these steps.

## State and cleanup

The consumed words become C1 through C5 or C6. The remaining words
are unchanged, except that the feedback variant stores d5 at q60–71.
B1, last, L, shift occupy q840–869. B2 occupies q870–881. The remaining
16 wires q882–897 return to zero. During step six C5 is zero except
when L=5, where C5=last. Clearing this copy temporarily supplies the
second 12-bit work register. The updated flags distinguish a retained
C5 from a newly written one.

For each update f=d/last. On a complexity increase, last becomes
last*f and the previous B1 contributes f*B1 to the next coefficient.
The branch history for step five can be erased because only the old
(2,2) path to (3,1) has nonzero C2+B2. At step six only the old (2,3)
path to (4,1) has nonzero C3. The new shift equals one exactly on growth.

## Sixth feedback

Use the four-word normalized coordinates a,r,t,u from Exp-433.
Here b is the previous last discrepancy, c is the old C1, and f=d4/b.
The following expressions give the feedback XORed into S5, using
characteristic-two arithmetic. The oracle instead takes the dot product
of the updated connection polynomial with the original five symbols.

| Old (L, shift) | Feedback |
| --- | --- |
| (0,5) | 0 |
| (1,4) | a*t^2*r |
| (2,2) | a*t^2*r + b*c^2*(c+r) |
| (2,3) | a*t^2*(u+t^2) + a*u^2 |
| (3,1) | a*t^2*r + b*c^2 + b*f^2 |
| (3,2) | a*u^3 + a^2 |
| (4,1) | b*f^2 |

## Reproduce

Follow the [Exp-433 instructions](../exp-433-bm-encoder/README.md)
to regenerate the ignored bank KMB. From the Git root run

~~~powershell
python experiments/exp-434-fifth-update/verify.py
~~~

The verifier checks all 898 wires and phase in both directions against
the reference BM implementation. For length six the panels cover all
4,096 embedded GF(4) sequences, 7,168 constructed rows forcing zero
and nonzero discrepancies, and 4,096 uniform GF(4096) rows. Both of the
first two panels cover 14 transitions. Counts include repeated rows.
These are basis-state checks. Longer prefixes require a new layout
for B3, shift eight and workspace before any full-bank claim.
