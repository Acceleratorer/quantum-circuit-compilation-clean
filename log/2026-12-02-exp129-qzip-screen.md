# exp-129 — public qzip screen

- Source: `alexchilton/qcc-schur-dqi-rebuild` (public Kaggle dataset).
- Local files staged under `kaggle/staging/exp129-qzips/`; no binaries copied
  into the Git source tree.
- Official local verifier used with the Windows `kickmix` runtime for the
  chemistry files and a 2,048-shot DQI smoke run.
- Kirill DQI: Q=1,818, mean T=583,422.93. The static Q²T floor is ~1.927e12,
  versus the retained DQI component around 3.05e11; this fails before hidden
  salt and repetition effects.
- Kirill inverse smoke: Q=95, score 163,807.11; retained inverse frontier is
  about 60,146.
- Decision: no submit; keep searching for a new source-owned construction.
