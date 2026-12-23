# Exp-212 • Joint replacements in chemistry loaders

Run `python experiments/exp-212/group_scan.py path/to/exp208/submission.zip`. The script uses [exp-211](../exp-211/loader_scan.py) to simulate 1,219 addresses in both directions. It drops any row where one of the five target words has zero parent amplitude. Results are printed as JSON lines, one per loader.

## Search model

On the retained rows, the input bits, constant and original CCX products are linearly independent over GF(2). Express each output bit in that basis and record the 35-bit output mask of each product. The masks are distinct and nonzero. A group of three or four whose masks XOR to zero has rank one less than its size. Such groups could potentially save a gate.

For each group, the search allows one control to be any XOR of its original control signals. The other may use any XOR of the constant, 46 input wires and the first 82 product values. For each first control the normal form of a product is linear in the second control, so elimination covers every such second control. After projecting away the other original products and inputs, a replacement must have zero residual outside the original basis. A minimal replacement set must span the even-parity subspace on the group. The test combines the achievable even vectors and reports their rank.

This is a necessary condition for the specified replacements. It permits reading signals irrespective of lifetime and assumes unchanged product functions outside the group. Any match still needs scheduling, phase correction and official verification. A miss leaves other controls, changes to downstream products and larger groups open.

## Result

The [15 loader records](../../evals/2026-12-20-exp212/summary.jsonl) cover 359 triples and 3,395 quadruples. Only zero-based CCX indices 66, 78, 87 and 128 in slot 13 reached the required rank of three. For this group, the first-step test excludes every control combination requiring any of the four discarded product functions. It gives rank zero on both the 2,103 common rows and the full 2,438 forward and reverse rows. The proposed rewrite cannot start under these assumptions. No archive was built.
