# D3 Flash 4-bit on Uzu 0.7.7: results

**2 December 2026. Uzu 0.7.7 keeps the answers of 0.6.15 but is slower: about
48 ms more per call.** Mirai's D3 Flash pack on the current Uzu release gives
the same answer as on 0.6.15 for 1,333 of 1,336 cases. It scores 647/754 on
the test split, against 646 for 0.6.15. Its calls take 121 ms instead of 73 ms
on context, and 156 ms instead of 109 ms on routing, at the same memory
(4.2 GiB sampled RSS). Protocol fixed before any prediction:
[UZU_077_D3_FLASH_M_PROTOCOL_20261202.md](UZU_077_D3_FLASH_M_PROTOCOL_20261202.md).
References are synthetic and agent-authored, pending human review.

[Aggregate](evidence/uzu-077-20261202/analysis.json) ·
[1 November results](DEPLOYMENT_VARIANTS_RESULTS_20261101.md)

## Scores

One sealed archive per pack, attempt 001, all 1,336 cases `ok`. Correct / all
(TEST), median call time of the main pass.

| Pack | Uzu 0.6.15 (1 Nov) | Uzu 0.7.7 (2 Dec) | Identical answers |
|---|---:|---:|---:|
| Facade routing, easy /80 | 78 (46) · 109 ms | 79 (47) · 156 ms | 79/80 |
| Facade routing, advanced /96 | 92 (61) · 110 ms | 92 (61) · 156 ms | 96/96 |
| Facade routing, complex /96 | 88 (56) · 111 ms | 88 (56) · 160 ms | 96/96 |
| Context /132 | 118 (61) · 73 ms | 118 (61) · 122 ms | 132/132 |
| Capability /192 | 192 (96) · 263 ms | 192 (96) · 311 ms | 192/192 |
| Physics /48 | 40 (32) · 72 ms | 40 (32) · 121 ms | 48/48 |
| Passage relevance v2 /512 | 386 (189) · 85 ms | 387 (189) · 136 ms | 511/512 |
| Human confirmation, 9 options /90 | 71 (47) · 119 ms | 71 (47) · 173 ms | 90/90 |
| Human confirmation, 8 options /90 | 85 (58) · 106 ms | 85 (58) · 157 ms | 89/90 |
| **TEST total /754** | **646** | **647** | **1,333/1,336** |

The three changed answers: one easy-routing test case and one relevance
calibration case are now correct, and one 8-option human-confirmation case
moves between two accepted answers.

## Speed

Three interleaved rounds on 2 December, each starting both releases once with
a fresh server, in alternating order. Median call time (loopback HTTP), median
of the three round medians:

| Pack | Uzu 0.6.15 | Uzu 0.7.7 |
|---|---:|---:|
| Context | **73 ms** | 121 ms |
| Facade routing, easy | **109 ms** | 156 ms |

- Today's 0.6.15 passes match their 1 November timing (74 and 110 ms) and
  answers (all 212 cases identical), so the host did not change.
- Every round of both releases repeats its main-pass answers exactly. Round
  medians stay within 2 ms of each other.
- The slowdown is a nearly constant ~48 ms per call across all nine packs,
  short or long inputs alike. The server's own log reports 0.11–0.12 s per
  context request, so the time is spent in the engine, not in HTTP. Engine
  and pack changed together, and neither release loads the other's pack, so
  this run cannot say which of the two causes it.
- Uzu 0.7.7 is still faster than D3 Flash Q4_K_M on llama.cpp Metal (199 and
  291 ms on 1 November), and about as fast as D3 mini Q8 there.

## Reading

The reading rule fixed in the protocol is met: every case `ok`, TEST total
647 against 646, no pack loses a TEST case. **Uzu 0.7.7 replaces 0.6.15 as
the Uzu row of [RESULTS.md](RESULTS.md#deployment-variants-q4-and-uzu)**
(aggregates in [deployment-variants-20261202](evidence/deployment-variants-20261202/),
the llama.cpp variants unchanged from 1 November). Its speed is worse, and the 2.6× advantage over
llama.cpp reported on 1 November becomes about 1.6× (context, 199/121) to
1.9× (routing, 291/156). For on-device use, 0.6.15 with the 86f617b6 pack
stays the faster Uzu deployment for as long as the old pack remains
available.

## Limits

- One host (Apple M5 Pro, 64 GiB), with another virtual machine running
  during the passes. It affected both releases alike in the interleaved
  rounds.
- Uzu does not report its compute backend: Metal is requested, not observed.
- The stock CLI bootstraps its online catalogue at start (no egress
  isolation), as on 1 November.
