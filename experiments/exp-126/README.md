---
id: exp-126
title: DQI post-pass screen from checked-in artifacts
task: dqi
date: 2026-12-02
status: closed_no_binary_screen
---

# exp-126 — DQI post-pass screen

The repository documents the v12 DQI pass at 890 qubits and 367,880 static
Toffoli-like gates, but this checkout contains no `.kmx` or `.kmb` circuit
binary. The optimizer can only be evaluated on an actual built circuit; a
source-only grep cannot establish a gate reduction or correctness.

## Decision

Closed without a claim. Reopen when a reproducible build output is staged with
its official verifier inputs and receipt. The current rank-1 gate still needs
about 57,861 mean Toffoli reduction from the retained baseline.
