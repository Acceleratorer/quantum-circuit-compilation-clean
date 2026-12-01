# Paired ABI module note

The paired descent clips `B=[q1'=0]`, uses `q0'` and `q1'` while payload heads
and the `g[-2]/g[-3]` carrier are live, and routes convolution plus the `Y`
correction before restoring the line frame. The paired return consumes the
local `F` gap flag, computes the three point-product words `d/e1/e2`, and
applies the bottom route over `B,C,F,C2`. Reverse execution repays deferred
scale masks and performs the late P undo after normalization restoration.

The double-gap patch adds `B AND C` route repair and changes the lower/CG
selector to `B AND NOT F`; its own source note leaves a third adjacent law
unrepaired. Treat this as an interface map, not as proof of a complete circuit.
