# Exp-412 — p3/p4 pivot-flag relocation

## Adapter result

Exp-407 and Exp-408 each write pivot flags to `added[24:27]`. Exp-406 reads them from `added[27:30]`. This experiment adds a reversible adapter for the intermediate signature `L=7` in `added[24:27]`, with the intermediate shift field zero in `added[27:30]`.

The adapter moves the three flag bits in six stages. It borrows `added[0]` as a dirty ancilla for each 3-control X decomposition and restores it every time. It allocates no additional qubits.

Each stage plus adapter passed on all 768 BM states:

- p3: 4 transformed states, 764 exact off-branch identities, 0 phase flips, Q=78, 48 static paid Toffolis.
- p4: 2 transformed states, 766 exact off-branch identities, 0 phase flips, Q=78, 49 static paid Toffolis.

## Exp-406 decoder composition

Appending Exp-406's decoder stays at Q=78. It decodes the target states correctly: p3 4/4 and p4 2/2, with zero target phase flips. It does not preserve the off-branch BM states: 0/764 and 0/766 identities match, and all 386 phase flips in each composed circuit are on off-branch states.

Exp-406 is an all-domain decoder for pivot-code inputs. The p3/p4 stage plus adapter creates pivot code only on its selected branch and leaves other BM states unchanged. A branch-selective wrapper around every decoder operation, with a reversible selector that survives flag relocation and is cleaned afterward, remains necessary. These circuits are not complete BM decoders.

## Reproduction

```powershell
& ..\..\.venv\Scripts\python.exe experiments\exp-412-p3-p4-flag-relocation\flag_relocation.py
```

The script writes the adapter, both stage-plus-adapter circuits, both decoder compositions, and [result.json](result.json). All checks are limited to the 768 valid BM states: 256 exhaustive embedded GF(4) prefixes plus 512 GF(2^12) samples.
