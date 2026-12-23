# Contributing

Several people and agents work here at the same time. These rules keep their work from overwriting each other. The full logbook conventions are in [.claude/skills/logbook-conventions/SKILL.md](.claude/skills/logbook-conventions/SKILL.md).

## Experiment numbers

Each line of work numbers experiments in its own namespace. Glob your namespace first and take the next free number. Never reuse one.

| Namespace | Owner | Example |
|---|---|---|
| `exp-NNN` | Main line (Acceleratorer, Codex) | `experiments/exp-317/` |
| `exp-fNNN` | FinnVnoi, via pull requests | `experiments/exp-f230/` |
| `exp-cNNN` | Claude Code sessions | `experiments/exp-c001/` |

A new contributor gets a new letter. Record it in this table in the same pull request.

## Every experiment

- Put `README.md` with YAML frontmatter (`id`, `title`, `task`, `status`, `date`) in `experiments/<id>/`. `id` must match the folder name.
- Write the hypothesis or prediction before the run, then the measured result.
- Commit code, configs and `results.json`. Keep `.kmb`, `.kmx`, `.npz` and `.zip` files out of Git and record their SHA-256 instead.
- Copy every number from verifier output. Write `unknown` for anything you did not see.
- Never edit `experiments/INDEX.md` by hand. Run `python scripts/build_index.py`.

## Submitting to Kaggle

- The team shares five submissions per UTC day. Run `kaggle competitions submissions google-verifiable-quantum-circuit-compilation` first and count today's entries.
- Submit only an archive whose members all passed the official verifiers locally. Name the experiment ID in the description.
- Record the submission ref, archive SHA-256 and final score in the experiment README.
- When a score beats the team best, update the status table at the top of [README.md](README.md). Put the details in the experiment and in `log/`, not on the front page.

## Git

- Fetch before you push. Merge, never force-push `main`.
- To contribute from a fork, branch from the latest `upstream/main` and open a pull request.
