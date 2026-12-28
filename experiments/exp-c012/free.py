import numpy as np
P=np.load("P.npy")   # (step, row, cell)
b=np.minimum(P[6],P[7]).clip(max=0)            # +-4: leaves bits 0 and 1 alone; assumes a rebuilt loader can absorb it
print("+-4 moves: sum over all cells %.2f, best cell per row only %.2f mHa^2"%(b.sum(),b.min(1).sum()))
a=P.min(0).clip(max=0); print("any step 1..4, codes ignored: all cells %.2f, best per row %.2f mHa^2"%(a.sum(),a.min(1).sum()))
