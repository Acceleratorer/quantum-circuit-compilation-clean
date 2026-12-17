# exp-188 — Public V25 decoder redraw

This experiment submits the public V25 archive from
[`areebbb/qai-beyond-the-quantum-frontier-33-63900`](https://www.kaggle.com/code/areebbb/qai-beyond-the-quantum-frontier-33-63900),
which credits the goodpjw2008 decoder family. The 2026-12-16 public
leaderboard records that family at **33.63900**, 0.00002 above our exp-186
public result.

- Competition: `google-verifiable-quantum-circuit-compilation`
- Kaggle ref: `59977771`
- Status: `COMPLETE`; our public score **33.63900**
- ZIP SHA-256: `76a9bc044ad3c42c3f79ccc9e0f40f5560284d27fb561a09e3a89f3ed03abd98`
- ZIP: 18 members, CRC PASS
- InvSqrt: `eea0b104`, verifier PASS, cost `60094.03164783273`
- DQI: `e671ea68`, verifier PASS, cost `305004909445.0215`, zero observed value and phase errors
- Chemistry: verifier PASS, cost `244110463.54284614`
- Local default-salt geometric mean: `33.638930069247756`
- Source portfolio public score: `33.63900`
- Our leaderboard snapshot (2026-12-17 06:16 UTC): rank **504 / 5,038**; rank 1 **36.40105**

The V25 DQI differs by a commuting CX redraw. Its measured default-salt DQI
cost is above exp-186's `305001573287.28357`. The earlier public improvement
could come from a different verifier draw. Our terminal Kaggle result confirmed
the same five-decimal public score. This is a public compiled-circuit portfolio,
not a source-owned Top-1 result.

Large archive stays in local staging at
`tmp/research_public_refresh/new_areebbb_qai-beyond-the-quantum-frontier-33-63900/submission.zip`.
