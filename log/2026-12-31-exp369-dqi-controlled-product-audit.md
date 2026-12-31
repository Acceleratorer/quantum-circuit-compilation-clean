# 2026-12-31 — exp-369 controlled-product cost audit

Pulled Xudong Zhang's public DQI cost-anatomy notebook and saved output. KickMix measures the built-in GF(2^12) multiply at 75 CCX with control and 63 without. The notebook's “free multiply + 2 CCZ” is only a scenario; it gives no exact rewrite or phase/scratch proof. Our local decoder uses a custom rank-42 multiplier and a 12+42 CCX masked-update arithmetic subtotal before phase cleanup.

The literal unconditional substitution fails at `F=0, x=f=1, z=0`: it changes the value bit, and CCZ is diagonal. This rejects only that interpretation, leaving other measurement-assisted identities open. See the [audit](../experiments/exp-369-dqi-controlled-product-audit/audit.md), [receipt](../evals/2026-12-31-exp369-dqi-controlled-product-audit.json), and [retrieved kernel log](../experiments/exp-369-dqi-controlled-product-audit/run.log).
