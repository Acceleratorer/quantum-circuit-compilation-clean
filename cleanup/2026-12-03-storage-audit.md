# Storage audit — 2026-12-03

The current PowerShell byte audit sees about **2.29 GiB of logical file
content** across 23,919 files. The Explorer properties screenshot reports
66.5 GB of allocated size, which is inconsistent with the logical byte sum;
long NTFS paths and copied/generated staging trees are the leading suspects.
This audit therefore records logical bytes and avoids claiming a physical
disk total until an allocation-aware scan handles those paths reliably.

The dry-run cleanup identified 192 reproducible artifacts totaling
367,819,080 bytes (0.343 GiB). It protects `tmp/github_publish`, the
canonical source snapshots, and the official verifier data. Applying it
removes only generated `.kmb`, `.kmx`, `.npz`, archive, and Python cache files
outside those protected roots.

The Git repository keeps source code, logs, evaluations, tests, milestones,
knowledge notes, and compact receipts. Large circuit binaries and temporary
download outputs stay excluded by `.gitignore` and are regenerated only after
a source-owned candidate clears the resource gate.

The latest verified competition state remains recorded in `milestone/2026-12-03-exp147-source-dqi-screen.md`:

- best completed submission: `59272114`, score `33.62285`, rank `94`;
- current rank 1 snapshot: `35.16799`;
- no source-owned DQI candidate cleared the derived resource gate.
