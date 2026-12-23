# Exact finite word-step error change

Represent each symmetric row outer product isometrically by its lower triangle,
scaling off-diagonal entries by sqrt(2). Write its packed vector as E_i. Group
factor columns satisfy `X_gc=sum_i W_gic E_i`. Let

```
Res = sum_gc X_gc X_gc.T - target
```

Changing one encoded angle word changes just one decoded row. Define

```
d     = E_new - E_old
b     = sum_c W_gic X_gc       # factors before this word step
gamma = sum_c W_gic^2
```

Since each affected factor becomes `X_gc+W_gic*d`, the complete tensor update is

```
Delta = b d.T + d b.T + gamma d d.T.
```

For symmetric Res, expanding `||Res+Delta||F²-||Res||F²` gives

```
4 d.T Res b + 2 gamma d.T Res d
+ 2 ||b||² ||d||² + 2 (b.T d)²
+ 4 gamma (b.T d) ||d||² + gamma² ||d||⁴.
```

The first line comes from `2<Res,Delta>`. The remaining lines expand the
squared norm of Delta, including the cross term with `gamma*d*d.T`. This is
an exact finite change; d need not be infinitesimal and is obtained by directly
decoding the neighboring integer word. The implementation evaluates many
candidate deltas with one `Res@D` batch and computes the scalar contractions
columnwise. Floating-point evaluations are independently checked against
direct dense reconstruction; no symbolic or rational certificate is claimed.

After accepting one step, update the affected group factors by
`X_gc += W_gic*d` and residual by Delta, using b from before the step. W stays
fixed. The initial and final tensor errors use the same target with the
official baseline's fixed symmetry shift.
