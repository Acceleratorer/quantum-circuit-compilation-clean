---
id: exp-167
title: Jazivxt DQI replacement on exp-166 portfolio
task: portfolio
date: 2026-12-12
status: scored_public
---

# exp-167 - Jazivxt DQI replacement

This archive replaced only the DQI member in exp-166. The DQI circuit from
Jazivxt was independently verified with zero value and phase errors. The
inverse-square-root and chemistry members stayed byte-for-byte from exp-166.

## Evidence

| component | SHA-256 prefix | local score |
|---|---|---:|
| DQI | `57537566e6b8` | 305,022,845,950.2083 |
| inverse square root | `19ac00a3612d` | 60,127.786384860774 |
| chemistry | `45604eb24820` | 244,111,036.885797 |

The archive has 18 members, `testzip()` passed, and its SHA-256 is
`412043d716ac09470baa602b388e5eb739a41a86e55b937ee824957042a8a819`.
The local default-salt geometric mean projected to `33.6319485270`, up from
exp-166's `33.6318018157`.

Kaggle submission `59715160` completed with public score `33.58068`, below
exp-166 submission `59708689` at `33.63199`. The result shows DQI private-salt
variance; exp-166 remains the best account submission. Current Top 1 is `35.69941`.
