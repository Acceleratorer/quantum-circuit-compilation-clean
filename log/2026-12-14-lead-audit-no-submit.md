# 2026-12-14 — lead audit and slot preservation

The Alex Chilton private-salt survivor archive was downloaded and verified locally:

- Source: `alexchilton/33-64-lb-which-circuits-survive-private-salt`
- SHA-256: `729b6505b619e3ad4a1be919e92e209824263535019cd3be7cffeb15e2d90eb4`
- Checks: 18 members; `zip.testzip()` passed
- Components: DQI `de246c6a`, InvSqrt `e7528f5d`, chemistry `9114b43b`

Its InvSqrt component is below the champion `db223fc4`. A scan of the other newly indexed public kernels found repeats of the same older component families or the already tested exp-179/exp-180 components. No archive had evidence of a score above 33.63509, so the remaining submission slot was preserved.
