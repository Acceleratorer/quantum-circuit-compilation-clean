---
id: exp-c016
title: Public 34.03343 bundle, verified and submitted (submission 60762741)
task: portfolio
status: done
date: 2026-12-31
---

Source: kozykappa/34-03343-femoco, the goodpjw2008 "Past the One-Norm Kink" v52 lineage (Apache-2.0; credits and lineage on those notebook pages; Syed Asad Ali built the original circuits). Zip SHA-256 `885f515d...`.

All three unmodified official verifiers PASS on a private Kaggle CPU kernel (accelra/qcc-verify-koz-34-03343):

| task | cost | note |
|---|---:|---|
| invsqrt `54879dd2` | 58,450.38 | 200,540,928 shots |
| chemistry | 242,895,129.49 | 3,188 CCX per pass |
| dqi `fa058871` | 305,715,234,212 | 1 value error on the default salt; about 3.0432e11 on a clean draw |

Public score **34.03343**, new team best (previous 34.03312). The DQI file drew a failed shot locally, so its private draw is a risk; keep that in mind when choosing the final pair.
