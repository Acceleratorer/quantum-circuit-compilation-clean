# Exp-402 — V43 Frontier+ public bundle

Source: [Sameer Shaikh's V43 notebook](https://www.kaggle.com/code/sameershaikh27/quantum-circuits-what-would-close-the-gap).

Kaggle CLI submission **60788999** is COMPLETE at **34.03373**. It is the new team best, improving ref `60773620` (34.03365) by **0.00008**. The exact 18-member archive is 94,346,245 bytes with SHA-256 `980f8e657e870ad04fa93dbcee264dad74f80d651504d647a7fa33a505e69535`. Its ZIP CRC passed locally, and the `invsqrt.kmb`, `dqi.kmb`, and chemistry NPZ hashes match the notebook audit. The archive itself is kept in the local temp download, not in this repository.

## Component evidence

- Inverse-square-root: source notebook reports a full 200,540,928-shot pass, an alternate-salt pass, 25,230 operations, and SHA-256 `7a57c23aea027d5c67e0c14fa510bfa6aeee51074126287407189ac580e447a2`.
- DQI: byte-identical to the current portfolio component, SHA-256 `0ace79afe56467951eb891743bb7fe2946393da5f4d7aefb32f8e48a600d83fe`.
- Chemistry: source notebook reports dual-salt pass, 471,575 operations, and NPZ SHA-256 `31f132eb15e6eb3843a58e4f4238cc1918908ad52aa6746d4f4d8507b472c320`.

The notebook's local default composite is **34.033640598**, slightly below the previous incumbent 34.03365. Its public-score estimate is **34.033761789**, using the known public DQI component score. Kaggle confirmed **34.03373**, slightly below that estimate but above the previous team best.

The notebook credits the source components but has no standalone license field in its metadata. This experiment records the archive hashes and source link without copying the notebook or archive into the repo.
