# Milestone — exp-104 source portfolio

The v154 top-team source archives passed static provenance screening. The
Kaggle v2 run did not reach scoring: the chemistry generator exceeded the
7200-second wrapper timeout. Version 3 was pushed with a 21600-second build
timeout, but the private-kernel API currently returns 403, so no v3 receipt is
available and no submission was made.

The previous v150 DQI screen is already closed at `341.530B`, so this milestone
depends on the new ISR and chemistry members producing a materially better
portfolio projection.

## Public comparator

The public 33.31439 kernel reports `invsqrt=60,639`, `dqi=305.024B`, and
`chemistry=249.036M`, with a geometric score of `33.3278`. The v154 source
chemistry archive has an official archived score of `256.335M`, about 2.93%
worse. This closes the unmeasured v154 portfolio as a likely no-go for the
current `34.93773` rank-1 gate; any further work should target chemistry
loader cost or a better DQI/invsqrt pair rather than rerunning this portfolio.
