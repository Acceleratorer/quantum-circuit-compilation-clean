# Exp-438 · Route factors before field multiplication

The eight-symbol encoder now costs **17,544 Toffoli-like gates per direction** at Q900, down 3,240 (15.59%) from [Exp-437](../exp-437-eighth-feedback/README.md). The original configuration remains the default in earlier generators. The runner checks its serialized forward SHA-256 before benchmarking.

| Variant | Forward | Reverse | Rows per direction |
| --- | ---: | ---: | ---: |
| Original | 20,784 | 20,784 | 98,304 |
| [Updates only](routed.json) | 18,324 | 18,324 | 98,304 |
| [Updates and feedback](full.json) | 17,544 | 17,544 | 98,304 |

[Update costs](costs.json) and [full costs](full_costs.json) group gates by the stage that emits them. Some of the feedback for later discrepancies is emitted early. The unchanged initial bank costs 9,386 gates, including that early work.

## Why it works

For a word w and factor f, first write w·f into a zero temporary. On growth swap the temporary with w and exchange f with its inverse. The second product clears the temporary because (w·f)·f⁻¹ = w. Restore the factor registers. Without growth the two identical products cancel even when f is zero. Growth requires f ≠ 0.

For controlled additions, mask an entire operand into a clean 12-wire register, multiply once and erase the mask. During feedback these borrowed registers are B3 at step five and the cleared C5 and C6 at steps six and seven. During state updates they are B3, B3, C6 and C7 in order.

## Reproduce from the repository root

```powershell
python -B experiments/exp-438-factor-routing/basis.py
python -B experiments/exp-438-factor-routing/routing.py --updates-only
python -B experiments/exp-438-factor-routing/routing.py
```

The [primitive test](basis.json) checks 106,483 rows per direction using zero and all 12 basis words for each legal factor and growth flag, with random accumulator contents. The prefix tests check all wires and phase on the exhaustive GF(4) panel, forced discrepancies and uniform GF(4096) samples. These tests do not exhaust the full eight-word input space.

## Remaining budget

At the 216,804 target, a round trip leaves 181,716 gates for the remaining 62 symbols and all other work. That permits at most about 1,465 per symbol per direction on average before overhead. Even the eighth update alone costs 2,360. Next measure whether two adjacent updates can share a reciprocal while restoring their backup and scratch registers. No complete 70-symbol submission follows from this prefix alone.
