# Replay summary — old failed layer attempts under fixed wiring

Post-hoc replay. No model calls. Does not change MID2, MID3, or MID4 scores.

| run | condition | failed attempts replayed | compile now | still fail | items before | items after |
|---|---|---:|---:|---:|---:|---:|
| `model-test-mid2` | C | 21 | 0 | 21 | 11 | 11 |
| `model-test-mid2` | C2 | 23 | 2 | 21 | 9 | 11 |
| `model-test-mid` | C | 40 | 0 | 40 | 0 | 0 |
| `model-test-mid` | C2 | 40 | 0 | 40 | 0 | 0 |
| `model-test-hard` | C | 40 | 0 | 40 | 0 | 0 |
| **total** |  | **164** | **2** | **162** | **20** | **22** |

Flips: `model-test-mid2` C2 m08 initial (plain `norm_num`) and m15 repair (`unfold_norm`).
6 hard C attempts (h20, h21, h22 initial+repair) hit an import conflict with HardSrc.NatBasic.
Full table: `docs/MODEL_TEST_REPLAY.md`.
