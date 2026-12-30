# Exp-347: V42 fixed-point inverse compiler

`mzishran/vqcc-multi-pass-ccx-compiler-inv-chem` produced an 18-member archive whose only change from exp343 is `invsqrt.kmb` (`7f2811c4`). The source kernel log reports an official inverse verifier **PASS** over 200,540,928 shots at cost `58,450.3704` (rounded), below exp343's `58,450.38017` default run.

An independent local prefix verification also passed 262,144 shots (`max_x=16384`, 16 shots per input, seed `20261230`). The candidate was submitted as Kaggle ref **60728995** and is currently pending. The receipt records the archive and component hashes.

No duplicate submission will be made while this ref is pending. The public score and rank will be recorded after Kaggle reports `COMPLETE`.
