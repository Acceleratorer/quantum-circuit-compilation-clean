# Exp-328: new InvSqrt plus public Chemistry loader mix

Exp-328 starts from the independently verified exp327 archive and replaces only Chemistry loaders `angle_k_0.kmb`, `angle_k_1.kmb`, and `angle_k_7.kmb` with the public mix from `manwithacat/the-real-150k-was-the-friends-we-made`. The official Chemistry verifier passes 78,016 shots with cost `243995920.05198225`, a reduction of `113874.88490295` against the retained loader set. InvSqrt remains the exp327 circuit (`064a11…`) and independently passes all 3,133,452 legal inputs at one shot each.

`dqi.kmb`, `submission.npz`, the other 12 Chemistry loaders, and all other members remain unchanged. Candidate archive SHA256: `939a839a227ccbac8f2136c6383c3fc1f389289948f04e6eac93f7591c1efd2d`.

The three loader bytes are public artifacts; no restricted PR content was inspected. Kaggle submission is deferred while the daily allowance is exhausted.
