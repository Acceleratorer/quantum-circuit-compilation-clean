---
id: exp-f224
title: Audit Alex private-salt survivor archive
status: duplicate
 task: portfolio
date: 2026-12-23
---

## Evidence

Downloaded `alexchilton/33-83-lb-which-circuits-survive-private-salt` and inspected its output log and archive.

The archive members are byte-identical to the active Areeb/M15/exp-f212 mix:

- inverse SHA-256 `469dd662a7d2662da7f806f0dc5a5ad8ed24f79ff3118f3f921f7f257f6b513b`
- DQI SHA-256 `a245d193675198e073675895a0bff2b2877d027625ad53ed8438a9f6113d5cb1`
- chemistry NPZ SHA-256 `8d34195ef50214b21b41e5354f672a7137c68cfdbe1586127e014976dca7baba`
- archive SHA-256 `49e4d8a75fbf0125f5038b56f5d19da3e2af7d140c57f7512087c19970d59064`

The different archive wrapper cannot change the verifier result. No new submission was made.
