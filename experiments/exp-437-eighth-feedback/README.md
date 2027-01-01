# Exp-437 · Eighth Berlekamp–Massey update

Run from the publication repository in the same Python environment as Exp-435.

```powershell
python -B experiments/exp-437-eighth-feedback/eighth.py
python -B experiments/exp-437-eighth-feedback/state8.py
```

Both scripts generate local forward and reverse KMB files, reload them, and compare all 900 wires and phase against a classical prefix reference. The reverse test starts from the reference state. The remaining 62 words are random and must survive unchanged.

| Output | Static Toffoli-like gates per direction | Added since previous row |
| --- | ---: | ---: |
| Exp-435 seven-symbol state | 15,618 | |
| [Seven-symbol state with eighth discrepancy](feedback.json) | 17,512 | 1,894 |
| [Eight-symbol state](state8.json) | 20,784 | 3,272 |

The feedback circuit accumulates corrections during the earlier updates. It needs no externally supplied coefficient window. During the eighth update, L=6 parks C6 in the B3 slot and L=7 clears C7 using the last pivot. This frees two field words for reversible division. At shift one, use B3 only for L=4 and apply its contribution before clearing the factor.

The output holds C1 through C8 on q0–95, the suffix on q96–839, B1 and the pivot on q840–863, low length and shift bits on q864–869, and B2 and B3 on q870–893. The high length and shift bits occupy q898 and q899. Wires q894–897 return to zero.

## Next experiment

A forward and reverse traversal costs 41,568 gates. Under the fixed-cost 216,804 target this leaves 175,236 for the rest of the decoder, about 1,413 per remaining word per direction before other work. The eighth step alone costs 5,166 per direction. Test sharing the field inversion across two updates and account for restoring the backup before extending this design. A complete decoder still needs all 70 words and end-to-end verification.
