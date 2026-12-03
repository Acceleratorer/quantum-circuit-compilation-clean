# Storage audit — 2026-12-03

The workspace had grown to roughly 35.4 GB in generated Kaggle artifacts:

- `kaggle/staging/`: about 18.4 GB, mostly generated `.kmb` files and submission archives.
- `tmp/` outside `github_publish/`: about 13.8 GB, mostly repeated candidate outputs and downloaded notebook outputs.
- `tmp/github_publish/` ignored files: about 3.1 GB, including nested staging data and caches.

The cleanup removes only reproducible, ignored artifacts. The Git repository keeps source code, logs, evaluations, tests, milestones, knowledge notes, and compact receipts. Large `.kmb`, `.zip`, `.npz`, and temporary download outputs remain excluded by `.gitignore` and must be regenerated only after a source-owned candidate clears the resource gate.

The latest verified competition state remains recorded in `milestone/2026-12-03-exp147-source-dqi-screen.md`:

- best completed submission: `59272114`, score `33.62285`, rank `94`;
- current rank 1 snapshot: `35.16799`;
- no source-owned DQI candidate cleared the derived resource gate.
