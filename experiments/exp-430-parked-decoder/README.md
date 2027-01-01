# Exp-430 ? Compose four BM branches at Q78

Run p3/p4 first to release q74. After each of p3/p4, p0 and p1,
use q74 to detect L=0 and even shift. Swap the 11 scratch positions
listed in result.json into q48?58 and assign a unique odd shift.
This keeps q33 clean for p2 HMR. After p2, undo the swaps for
L=0 and odd shift. The retained shifts distinguish the outputs.

| Input | Rows | Output words | Final (L, shift) |
|---|---:|---|---|
| p3/p4 | 6 | original prefix | (0,5) |
| p0 | 14 | original prefix | (0,3) |
| p1 | 37 | original prefix | (0,1) |
| p2 | 648 | Exp-427 pivot code | (0,0) |
| residual | 63 | unchanged | unchanged |

Each target clears q48?71. The checks cover all 78 wires and phase
on the same 768 basis inputs with three simulator seeds, including row
263. This is a mixed representation. The next step is controlled
multiplication of the three p2 ratios by the first field word, preserving
the other 120 rows. The two residual signatures still need decoders.
The scratch and tag assumptions are corpus-specific. No full DQI score
or superposition guarantee follows.

## Cost

The first composition with the Exp-418 cleanup used 35,522 static
Toffolis. Replacing its 14-control recursive gate by a reversible chain
borrowing q48?59 reduces cleanup from 12,287 to 49 and total cost to
23,284. Each pass restores the borrowed bits. XORing the two target
updates cancels every term depending on their initial values.

## Reproduce

From the Git root with the project Python environment active, generate
the ignored KMB inputs in order, then build and simulate parked.kmb.
The script checks input hashes and reads back the serialized output.

~~~powershell
python experiments/exp-415-selective-bm-decoder/selective_decoder.py
python experiments/exp-418-p3-p4-composed-selective-decoder/compose_selective.py
python experiments/exp-421-p0-selective-decoder-tail/p0_selective_tail.py
python experiments/exp-423-p1-selective-decoder-tail/p1_selective_tail.py
python experiments/exp-427-p2-quotient-cleanup/p2_quotient_cleanup.py
python experiments/exp-430-parked-decoder/compose.py
~~~
