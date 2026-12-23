# Public Chemistry refresh — 21 December 2026

No retained-cost improvement was found in this bounded refresh of recent Chemistry-specific public outputs. Retained Chemistry cost is 244110047.1322686. The [source record](../evals/2026-12-21-public-chemistry/sources.json) records Kaggle API listing timestamps; exact notebook version numbers were not obtained. Upstream receipts are claims from downloaded output artifacts, not new local verifier runs.

| Public notebook | API last run, UTC | Result |
|---|---|---|
| [varianceofx assignment refit](https://www.kaggle.com/code/varianceofx/qcc-chemistry-assignment-refit) | 2026-12-20 12:11:56.717 | Receipt matches retained cost and known family hash. |
| [Omra assignment guard](https://www.kaggle.com/code/omralinovtllama/vqcc-chemistry-refit-assignment-guard-c-u) | 2026-12-20 14:09:52.340 | Receipt claims 244110051.08436158, worse by about 3.95209; same scored T/Q counts. |
| [Leaf-port Chemistry swap](https://www.kaggle.com/code/ghazarosbarseghyan91/vqcc-leaf-port-chemistry-swap) | 2026-12-21 00:16:51.520 | All 15 loader bytes match the retained archive; NPZ matches exp-208's older coefficients. |

The [upstream variance receipt](../evals/2026-12-21-public-chemistry/upstream_variance_receipt.json) matches lambda_eff 46.86214096693458, T12862, Q405 and the already verified family hash. The [upstream guard receipt](../evals/2026-12-21-public-chemistry/upstream_guard_receipt.json) has the same T/Q with slightly worse normalization.

The [fresh guard comparison](../evals/2026-12-21-public-chemistry/guard_graph_summary.json) verifies all 16 Chemistry member hashes from selective public ZIP reads. Across all 15 loaders the ordered CCX/HMR/Z/CZ operations and operands are identical, as are all CCX control/product truth sequences on the reachable forward/reverse rows. The 91,294-operation reduction consists entirely of 90,822 CX and 472 X removals. This supplies no new reachable nonlinear graph or Toffoli reduction. It is not an unrestricted phase/unitary proof: no official verification was rerun, and affine blocks can differ on arbitrary wire states. The full bundle hash was not recomputed during selective transfer. The old cached guard archive was checked and rejected as stale before using the fresh member hashes.

The independent [leaf comparison](../evals/2026-12-21-public-chemistry/leaf_comparison.json) streams all 16 Chemistry members from both ZIPs. Only `submission.npz` differs: leaf SHA `1c5364527d422b65eb8f27e00b7be2fdb1f258fb432b0a6333e5052a39a54294` is the previously verified exp-208 coefficient file, with known cost 244110051.09578738. Repeating its full verifier or submitting it would not improve the retained result.

Only Chemistry artifacts were inspected. No downloaded notebook code was executed, no remote resource was changed and no new archive was submitted during this refresh. Raw public downloads remain in ignored workspace scratch directories.
