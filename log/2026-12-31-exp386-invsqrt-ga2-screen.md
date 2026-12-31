# 2026-12-31 — exp-386 InvSqrt two-bit Step-A guard

On the local source-generated InvSqrt build, `gA=2` saves 10 static Toffolis but adds one qubit and worsens local cost by **690.55**. Both builds use identical tables and pass the exact rewrite plus 4,096-shot boundary-aware phase checks; this is not a full official verifier run. No score improvement or submission is claimed. See the [experiment](../experiments/exp-386-invsqrt-structural-screen/README.md) and [receipt](../evals/2026-12-31-exp386-invsqrt-ga2-screen.json).
