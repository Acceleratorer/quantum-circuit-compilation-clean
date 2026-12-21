# Verified InvSqrt update and server result

Exp-279 submission 60229460 is COMPLETE at **33.68119**, up 0.00337 from 33.67782. The 17:22:38 UTC leaderboard snapshot places Accelra 303/5,358, leader 36.97325. Exact source attribution, binary/archive hashes and validation scopes are in [exp-279](../experiments/exp-279/README.md).

The only replaced member is Atakan Aldemir's public Apache-2.0 InvSqrt 2dc42c7a, last-run 13:59:47 UTC. The seventeen other member hashes remain identical. The existing Chemistry family is retained because its measured cost is lower than the newly downloaded source's Chemistry receipt. No notebook code or downloaded notebook log was executed or inspected.

Two matching upstream 200,540,928-shot PASS receipts, independent all-x one-shot validation, and two limited 64-shot/x checks justified staging and submission. The two local standard full runs subsequently completed PASS. The default metrics exactly reproduce the upstream default. Both runs restore all 12,241 original chunk results to order before the unchanged official aggregation; exp-280's bounded sequential/parallel comparisons matched every metric exactly.

The previous projection 33.6811982183 was not a server result. It remains in the immutable archive audit, labeled as a projection from a rounded incumbent score and sampled upstream mean. The actual 33.68119 takes precedence. No duplicate submission is made after local full verification finishes.

The same checkpoint closes exp-278's five sign-gauge proxy trials with no loader improvement. Large binaries, shard results and numerical arrays remain under ignored workspace storage; tracked sources, tests and small JSON receipts remain separated by experiment. Top 1 is still unachieved.
