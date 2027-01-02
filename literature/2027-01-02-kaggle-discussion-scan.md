# Kaggle discussion scan · 2027-01-02

Read-only scan of recent official competition Discussions. Distinguish host rulings from participant reports; none of the participant estimates below are leaderboard certification.

## Host eligibility ruling

The host's [Clarification on Prize Eligibility, Circuit Generators, and Open-Source Reuse](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/discussion/768065) says reuse of public compiled circuits is allowed for leaderboard/medal participation. Cash-prize winners must provide Apache-2.0 source, methodology, and rebuild instructions that programmatically generate every submitted circuit. Official reference generators, compatible permissively licensed generators with attribution, and reimplementations of public ideas are allowed. Exp-450 is therefore a leaderboard/medal candidate, not a cash-prize-ready artifact without generator provenance.

## DQI correctness and score evidence

- The [Jan 2 local-verifier discussion](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/discussion/775833) reports that the current `kickmix` binary needs Python 3.13+, and explains the geometric mean of per-task reference/cost ratios. It also reports memory and `reaction_depth()` limits on large circuits. These are participant observations, not host changes.
- The [M15 zero-divisor report](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/discussion/772837) describes rare errors in M15-family decoders. The author reports 11 failures across 20 runs and attributes six observed failing cases to exact-zero GF(2^24) inversion inputs; a targeted low-rank guard is suggested but not validated. Treat this as a warning about salt sensitivity for that family, not evidence that V40 or Exp-450 has the same failure mode.
- A [900-qubit discussion](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/discussion/766353) reports that smaller-qubit public variants paid more Toffolis or had failures. This supports keeping the current Q900 constraint in resource screens, but the cited salt counts are participant reports.
- The [Jan 1 frontier briefing](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/discussion/775653) records the observed 38.59177 leader and reports chemistry-loader improvements and DQI salt-sweep risks. Its local costs are author-reported; the leaderboard score itself is described as observed.

## Reusable optimization lead

The [Deferred Phase-Repair briefing](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/discussion/763915) reports a re-verified inverse-sqrt gain from delaying phase fixes until values are live. Later public V40 already uses an improved inverse; this discussion is background, not a new candidate for the current archive.
