# Exp-439 · Both discrepancies from the incoming polynomial

[Exp-436](../exp-436-shared-feedback/README.md) used the squared connection polynomial at even index n when 2L ≤ n. It reverted to sequential BM for 333 pairs. This experiment removes the intermediate coefficient update for every pair, including those 333.

## Identity

Let C and B be the incoming connection and backup polynomials with constant coefficient one, S the input series, s the shift and b the last nonzero pivot. Write [t] for coefficient extraction. All additions are XOR.

    d0 = [n] C S
    d1 = [n+1] C S + C1 d0 + (s == 1) d0² / b

The first BM update adds (d0/b) x^s B to C. Thus the correction to the second raw convolution is (d0/b) [n+1-s] B S.

To evaluate that coefficient let m = n-s be the last growth index and J the complexity of B at that growth. Then m+1 = L+J and [m] B S = b. Expand [m+1] C B S in two ways.

* With C on the outside, terms of degree 2 through L multiply zero residuals of B S at indices J through m−1. This leaves [m+1] B S + C1 b.
* With B on the outside, its terms of degree 1 through J multiply zero residuals of C S at indices L through m. This leaves [m+1] C S, equal to d0 when s=1 and zero otherwise.

Combining these gives the formula above. Before the first growth C=B=1, b=1 and s=n+1. The correction is S0² for n=0 and zero otherwise because the preceding symbols are zero.

## Implementation and checks

Run `python -B experiments/exp-439-pair-closure/pair.py` from the Git root. The script first exhausts all 65,536 eight-symbol GF(4) inputs against sequential BM. For 224 length-70 GF(4096) fixtures it then tests each of 35 pairs independently in both directions. The odd contribution from C1 is applied before changing the even word. The reverse test starts from the independent reference output. Each window checks phase, all untouched wires and simulator operation counts.

| Outputs | Gates per final window | One-way total | Peak qubits |
| --- | ---: | ---: | ---: |
| [d0 and d1](result.json) | 324 | 111,300 | 889 |
| [d0/b and d1](factor.json) | 408 | 114,240 | 889 |

Each variant covers 7,840 pairs in each direction. The second reuses the live reciprocal to replace d0 with the first update factor. Two products add 84 gates. A separate divide with this same inverse circuit costs 300, so fusion saves 216 per pair or 7,560 over 35 pairs relative to that implementation.

## Decision

Reject the full direct convolution as a standalone schedule. It spends 222,600 gates for a round trip even before BM updates, exceeding the 216,804 estimate. The host still supplies the raw bank for each pair, coefficient slices, pivot and shift flag. No state routing cost is included. The balanced square method remains cheaper on its domain. A future hybrid needs to price coherent selection explicitly, since a rare branch still costs gates when compiled with quantum controls.
