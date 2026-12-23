# Exp-218 • Dead words across the chemistry loader chain

Run `python chain.py submission.zip` with exp-208 and `python test_chain.py` for 200 seeded comparisons against exhaustive search on small tables.

The model holds every retained CCX product function and carrier parity fixed. It grants unrestricted XOR access to the retained products, address bits, constant and input parities equal on both passes. The trace verifies each product has identical values in both directions. The carrier assumption excludes rewrites changing those input functions. Scheduling and phase repair would require further checks.

For each word position, propagate the span of allowed changes from the previous slot, add the current feature span, and intersect with the space supported on zero-amplitude parents. All 75 forward dimensions are zero. The backward pass starts with arbitrary dead-word edits at the final slot. A product can be omitted only if every target bit can be expressed without it using both neighboring change spaces.

The independent local test drops rows where either endpoint is dead. It then allows up to two further changed addresses per bit. A zero syndrome admits a single edit and equal syndromes admit a pair. The solver tracks which product coefficients can change under these edits or under a kernel vector. This relaxation does not certify chemistry accuracy.

Across all 3,220 products, the [results](../../evals/2026-12-20-exp218/summary.json) contain no deletion even under the two-edit test. A different product basis or larger coordinated table changes remain open. No archive was built.
