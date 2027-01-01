# Exp-442 · One reciprocal per growth block

The [raw-input circuit](block.json) maps 70 symbols to the final BM state for growth at indices 0 and 35, including the 35th-root witness from Exp-441. It uses 876 qubits and 25,596 Toffoli-like gates each way. The old 178,416 one-way figure counted only repeated long-gap corrections on that witness. Here no host supplies intermediate coefficients, discrepancies or states.

The schedule is fixed at compile time. It requires S0 nonzero, S_i = S0 r^i for i < m, and b = S_m + r S_(m−1) nonzero. The rest of the input is arbitrary. This is a specialized BM encoder, without a growth detector, general decoder or phase oracle.

## Block identity

Suppose a noninitial growth at index m changes complexity from J to L=m+1−J. Let B denote the pre-growth connection polynomial, D its backup of complexity K, and b the pivot. Put h=L−J. The next h steps cannot grow. Form a unit series H with H_t = [x^(m+t)] B²S / b for 0 ≤ t ≤ h. Then the update factors for these steps are the positive-degree coefficients of F=1/H modulo x^(h+1).

To see this, write the new connection through step t as B F_(≤t) + g x^(L−K) D where g is the growth factor. In its product with BS, the D term vanishes at degrees m+1 through m+h. Those coefficients reference BS only at indices J through m−1, where the old recurrence holds. In the product with F truncated at degree t, the coefficient at m+t uses only B²S at indices m through m+t. At m the coefficient of B²S is b since m≥2J. Each update therefore cancels the next coefficient of HF. At initial growth J=0 the term b x^L already exists, so XOR b into the final update factor if the block reaches t=L.

[Classical checks](general.json) compare the factors to sequential BM across all 65,536 length-eight GF(4) inputs and the 224 length-70 fixtures. Short blocks dominate those fixtures. Extending the circuit to arbitrary J and coherent scheduling is still open.

## Circuit for J=1

The input has 70 little-endian 12-bit words and three zero words. Compute r=S1/S0. Accumulate B²S in descending index order, clear the geometric prefix and replace S0 by g=b/S0. Normalize the tail by b. To invert H in place, successively raise it to powers 1+2, 1+4 and 1+16 as needed. The product of the exponents is 63 and H^64=1 modulo x^35. Squaring is linear over GF(2). Descending target order keeps the sources unchanged until their last use.

Finally form C=(1+r x)F + g x^m. Word 0 holds C_m, word 1 holds B1, word m holds b and words m+1 through 2m−1 hold C1 through C_(m−1). Both length and shift equal m. The unused prefix and scratch are zero and the suffix is untouched.

## Reproduction

~~~powershell
python -B experiments/exp-442-gap-block/block.py
python -B experiments/exp-442-gap-block/boundary.py
python -B experiments/exp-442-gap-block/general.py
~~~

The main test reloads both KMBs and checks all wires and phase against independent reference states for the witness, 1,024 seeded tails and 96 forced cancellations. [Boundary checks](boundary.json) add 640 rows across ten shorter sizes. Each reverse test starts from the reference output.
