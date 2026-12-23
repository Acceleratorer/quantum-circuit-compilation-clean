# Exp-211 • Chemistry loader deletion screen

Run `python experiments/exp-211/loader_scan.py path/to/exp208/submission.zip` with the [exp-208 hybrid](../exp-208/README.md). [Per-loader results](../../evals/2026-12-20-exp211/summary.json) cover all 15 circuits and 1,219 addresses in both directions.

The simulator checks the original word transitions, then omits one CCX at a time. It treats HMR as a data reset and ignores phases. For each required output bit, the search permits any affine combination of all final wires, even if the combined map would be irreversible. It also ignores word positions whose parent amplitude vanishes in the original Givens tree, following the [BLTC dead-word observation](https://www.kaggle.com/datasets/manwithacat/bltc-kit). The inputs to each direction remain fixed.

None of 3,220 deletions survived. Before affine repair, even the smallest difference affected 22 address-direction pairs. Among 1,677 products that feed outputs without another nonlinear use, no two in the same circuit have identical output masks. This excludes a direct merge requiring equal masks. Coordinated changes across loaders and new product decompositions remain possible.

With all other costs fixed, saving three CCX per pass would change the score estimate from 33.64876 to about 33.65399. That would exceed the 13:55 UTC rank-300 mark of 33.65341. No candidate was submitted.
