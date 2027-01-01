# Exp-432 — Four-symbol decoder at 6,224 static Toffolis

The compiled decoder still uses 78 qubits. It recovers four GF(4096)
words from the Exp-407 BM state and clears 30 auxiliary wires. Relative
to Exp-431 the static reduction is 19,660 gates (75.95%). Mean executed
Toffolis on the original panel fell from about 25,099 to 5,771.

| Component | Static paid gates |
| --- | ---: |
| Revised p2 stage | 3,379 |
| Two protective swap pairs | 4 |
| Remaining decoder | 5,062 |
| Before linear pass | 8,445 |
| Savings across 447 blocks | 2,221 |
| Serialized result | 6,224 |

## How it works

Two consecutive identical cube XORs cancel. For each rank-one product
term, conjugating a single controlled update by CNOT fanout restores
existing target data. Temporary ANDs use the clean serial measurement
wire when it is idle. In the final scaling step both a and its
zero-preserving inverse vanish on p3/p4. The swaps alone need guards.

For a run sharing one quantum control, let A be the binary map when
the control is set. Column elimination corrects column i by adding
v = A[i] XOR e_i when a linear form f is true. Choose f to vanish
on earlier columns and on v, with f(e_i)=1. Each update is its own
inverse and costs one CCX plus basis changes. The pass checks both
control values against the original matrix before replacing a run.
It stops at every unrelated instruction, including condition changes.

## Reproduce

From the repo root with project Python active, run

~~~powershell
python experiments/exp-432-compact-prefix/compact.py
~~~

The script emits compact.kmb locally, reads it back and writes
[result.json](result.json). It checks original prefix values, all
auxiliary bits and phase on 768 inputs with three simulator seeds,
then on disjoint panels of 1,536, 4,096 and 8,192 inputs. All passed.
The last panel was new to this experiment. The two earlier builders
retain their default behavior. Local regeneration matched both
Exp-427 and Exp-431 KMB hashes.

The result covers basis inputs at length four. The decoder runs in the
state-to-prefix direction. Its intermediate measurements prevent simply
reversing the instruction stream to encode prefixes. A longer reversible
schedule and full competition verification are outstanding.

## V7 transfer screen

The same adjacent first-control pass saved zero gates on the 15 chemistry
angle circuits and InvSqrt ([receipt](v7-screen.json)). On the DQI
member it matched 311,085 quantum CCX or CSWAP instructions and saved
zero gates ([receipt](v7-dqi.json)). The scan does not commute operations,
reorder controls or optimize across condition boundaries. No V7 score
improvement follows from the four-symbol result.

With the V7 archive and extracted DQI in a local directory, run

~~~powershell
python experiments/exp-432-compact-prefix/screen.py path/to/submission.zip
python experiments/exp-432-compact-prefix/dqi_screen.py path/to/dqi.kmb
~~~

The second scan writes a temporary 3.08 GB KMX export beside the input
and removes it on exit. Both scripts verify the pinned source hashes.
