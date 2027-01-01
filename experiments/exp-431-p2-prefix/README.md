# Exp-431 — Four-symbol BM state to prefix

The serialized Q78 circuit recovers all four GF(2^12) prefix words and
clears the 30 auxiliary wires. It costs 25,884 static Toffolis including
the Exp-427 p2 circuit, four protective swaps and a 10,901 Toffoli tail.

## Reproduction

From the repo root with the project Python environment active, run

~~~powershell
python experiments/exp-427-p2-quotient-cleanup/p2_quotient_cleanup.py
python experiments/exp-431-p2-prefix/prefix.py
~~~

The generator checks the Exp-427 KMB digest, writes prefix.kmb locally,
reloads it and records measurements in result.json. Exp-430 supplies
imports only. Its parked KMB is unnecessary.

## Design

For odd L the fourth coefficient is zero. Swap C3 bits 7 and 9 into
that word around Exp-427 so its selector and HMR wire start clean.
The p2 output has L=0, so the second swap leaves its data untouched.

Move the exceptional classes into unused flag patterns. For p1 remove
the backup copy of r and compute a=last/C3. For p0 use a=last.
Both produce (a,r,r^2,r^3+w), where w is zero for p0 and C3 for p1.
For (2,3) use (last,0,C1,C2+C1^2), and for (3,2) use (last,0,0,C1).
The common multiply step computes one inverse of a to erase all three
old ratios after the controlled product swaps. Shift the pivot into
place on zero-leading prefixes. Recover the flags from leading zeros
and two field identities on the output, then uncompute the predicates.

## Evidence and limits

The earlier composition passed the 768 examples but failed 709 of
1,536 additional inputs. The original p0 and p1 circuits selected
individual corpus cases. The new arithmetic version passes the same
development inputs plus a separate 4,096-row panel with zero-coordinate
cases. Both generated panels exclude previously used prefixes.
The unique all-zero prefix is in the original corpus only.

All checks compare 48 output bits to the original prefix, require 30
zero auxiliary bits and check phase. Three seeds reuse the 768 rows.
Each additional panel uses one seed. This establishes sampled basis
behavior for four symbols. It does not prove coherence or generalization
to longer BM sequences. The next integration question is whether a
larger decoder can afford this cost and supply the same packed input.
