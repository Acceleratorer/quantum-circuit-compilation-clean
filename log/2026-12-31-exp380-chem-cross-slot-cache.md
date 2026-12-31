# 2026-12-31 — exp-380 cross-slot Chemistry cache screen

Across 15 W82 slots, 1,167 high-only product events reduce to 1,154 distinct full-domain functions. Five functions recur across slots, for a maximum hypothetical saving of 13 CCX if a cache could persist. The verifier executes each `angle_k_i.kmb` member after `sim.clear_for_shot()` and rewrites its registers, so no source wire persists across slots; safe reuse is zero.

Independent replay of all 15 parent and no-op candidate circuits passes values, HMR phases, addresses, and scratch cleanup. The measured-family gate needs about 1,009 saved CCX. The reset behavior is pinned to `circuits.py` SHA-256 `fc027b52fdcebe14404f403a089122485d097ed65d03e6d989623d620b1ab68c` (reset function lines 522–524, call sites 539 and 553). See the [experiment](../experiments/exp-380-chem-cross-slot-cache/README.md) and [receipt](../evals/2026-12-31-exp380-chem-cross-slot-cache.json).
