# Exp-446 · DQI V7 width and repeated products

This screen reads the DQI member of submission 60808334, pinned by SHA-256 in [audit.json](audit.json). Source archive attribution is in the [V7 receipt](../../evals/2027-01-01-atakan-v7-60808334.json). It does not change the circuit.

## Width

The reader maps the KMB operand columns, checks the 840 quantum input wires and accounts for every opcode. Starting with 60 zero scratch wires, the tracker propagates the coefficient vectors of guaranteed affine equations. An unconditional CX updates the control column by the target column. A possible nonlinear write discards one independent equation if the target appears in any equation. An unconditional HMR then contributes the equation that its output wire is zero. This overestimates required width because it discards information on conditional writes and does not derive new relations from nonlinear identities.

[Width results](width.json) account for 162,489,710 operations and 317,939 static Toffoli-like sites. There are 799 runs with no remaining tracked equation, including 62,809 Toffoli-like sites in total. Every repeated pair crosses at least one such site. This rules out assuming a spare from this tracker throughout those intervals. It does not establish a 900-qubit lower bound.

## Product transport

The Boolean fingerprint uses fresh input labels for the 840 syndrome wires, 49,140 classical E bits and each HMR. XOR is linear and AND uses a commutative label with Boolean offset and idempotence rules. Two seed runs agree. Neither identified a matching product on a separate live wire. The 759 apparently inactive sites are heuristic classifications and are excluded from the transport search. No rewrite is justified by fingerprints alone.

The search pairs each recurring CCX product with its previous occurrence, ignoring affine offsets. For each of 3,482 pairs it propagates a target XOR difference through CX and SWAP in both directions. It grants matching endpoint products without charging for any affine correction. The relaxed screen ignores all phase costs and allows an unconditional forward HMR to clear differences.

| First obstruction | Forward | Backward | Relaxed forward | Relaxed backward |
| --- | ---: | ---: | ---: | ---: |
| Nested endpoint | 44 | 44 | 44 | 44 |
| Nonlinear contact | 2,972 | 273 | 3,438 | 283 |
| Conditional routing | 0 | 0 | 0 | 800 |
| Measurement | 35 | 2,313 | 0 | 2,355 |
| Phase contact | 431 | 852 | 0 | 0 |

The arrays in the receipt start with accepted pairs and end with endpoint control conflicts, both zero throughout. No pair survives this direct transport model. A group of products can have cancelling differences, so this test leaves joint linear combinations open.

## Reproduce

Run with NumPy and Numba from the Git root. Supply the extracted V7 DQI member. The width pass writes a local scratch array for transport.

~~~powershell
$member = '../exp426-atakan-20270101T0504Z/dqi.kmb'
python -B experiments/exp-446-dqi-width/width.py $member
python -B experiments/exp-446-dqi-width/transport.py $member
python -B experiments/exp-446-dqi-width/test.py
~~~
