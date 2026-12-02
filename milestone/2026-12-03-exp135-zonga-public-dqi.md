# exp-135 milestone — signed-digit archive rejected

The Zongaobian signed-digit/BM/Psi/QROM archive was independently checked with
the official DQI verifier. It is correct on the local sample, but its 883-qubit
decoder costs `364.958B` before the repetition penalty and `434.760B` under the
conservative gate calculation. Both exceed the current `257.362B` rank-1 gate.

The result narrows the public search: a new Top-1 route must reduce the DQI
resource charge materially below this archive and must include reproducible
source/generator evidence.
