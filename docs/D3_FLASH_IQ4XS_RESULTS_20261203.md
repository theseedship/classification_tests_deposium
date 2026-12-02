# Compact D3 Flash (IQ4_XS, 4.9 GB) on llama.cpp Metal: results

**3 December 2026. The 4.9 GB IQ4_XS keeps the 6.6 GB Q4_K_M's answers and
passes the reading rule fixed before the run: it becomes the compact D3 Flash
candidate for the 8 GB NVIDIA stack.** On the nine closed-choice packs it gives
the same answer as the Q4_K_M on 1,306 of 1,336 cases and scores 657/754 on
the test split, against 649 for the Q4_K_M. No pack loses more than 2 test
cases, and every case returns `ok`. It needs 1.6 GiB less memory (5.0 against
6.6 GiB sampled RSS) at the same speed. Protocol:
[D3_FLASH_IQ4XS_PROTOCOL_20261203.md](D3_FLASH_IQ4XS_PROTOCOL_20261203.md).
References are synthetic and agent-authored, pending human review.

[Aggregate](evidence/d3-flash-iq4xs-20261203/analysis.json) ·
[Q4_K_M and Uzu, 1 November](DEPLOYMENT_VARIANTS_RESULTS_20261101.md) ·
[Uzu 0.7.7](UZU_077_D3_FLASH_M_RESULTS_20261202.md)

## Scores

Same llama.cpp `efe3626b` Metal build, one sealed archive per pack, attempt 001.
Correct / all (TEST), median call time of the main pass, sampled RSS.

| Pack | Q4_K_M, 6.6 GB (1 Nov) | IQ4_XS, 4.9 GB (3 Dec) | Identical answers |
|---|---:|---:|---:|
| Facade routing, easy /80 | 79 (47) · 292 ms | 79 (47) · 284 ms | 80/80 |
| Facade routing, advanced /96 | 94 (62) · 290 ms | 94 (62) · 284 ms | 96/96 |
| Facade routing, complex /96 | 91 (59) · 294 ms | 91 (59) · 288 ms | 96/96 |
| Context /132 | 122 (59) · 198 ms | 121 (60) · 195 ms | 129/132 |
| Capability /192 | 192 (96) · 584 ms | 192 (96) · 574 ms | 192/192 |
| Physics /48 | 39 (32) · 197 ms | 40 (32) · 194 ms | 45/48 |
| Passage relevance v2 /512 | 381 (187) · 205 ms | 396 (197) · 202 ms | 493/512 |
| Human confirmation, 9 options /90 | 73 (49) · 300 ms | 72 (48) · 292 ms | 88/90 |
| Human confirmation, 8 options /90 | 86 (58) · 291 ms | 84 (56) · 286 ms | 87/90 |
| **TEST total /754** | **649** | **657** | **1,306/1,336** |
| Sampled RSS | 6.6–6.7 GiB | 5.0–5.1 GiB | |

- The three routing tiers and capability are answer-for-answer the same.
- The gain is on passage relevance v2 (+15 cases, +10 on test). The
  answers spread over the three classes almost exactly as with the Q4_K_M
  (185/156/171 against 183/158/171 for direct, partial and no usable evidence), so it is
  case-level, not a shift towards one class.
- The small losses are on human confirmation (−1 and −2 test cases) and
  one context case. Together they stay within the rule's margin of 3 per
  pack.

For reference, Mirai's 4-bit D3 Flash on Uzu 0.7.7 scores 647/754 in 4.2 GiB,
at 121 ms on context.

## Speed

Three interleaved rounds on 3 December, each starting both files once with a
fresh server, in alternating order. Median of the three round medians:

| Pack | Q4_K_M | IQ4_XS |
|---|---:|---:|
| Context | 197 ms | 195 ms |
| Facade routing, easy | 287 ms | 285 ms |

The two files run at the same speed on Metal, within about 1%. Every
round repeats its main-pass answers exactly. Today's Q4_K_M passes also
reproduce its 1 November answers on all 212 cases.

## Passage evidence

Added by a dated amendment after the reading, so that the file is a full
observation in [RESULTS.md](RESULTS.md) beside the Q4_K_M row:
`passage-evidence-v1`, test split, 128 pools, 728 calls, all `ok`, 5.1 GiB.

| Axis | Q4_K_M (1 Nov) | IQ4_XS (3 Dec) |
|---|---:|---:|
| Passage relevance /512 | 247 | 252 |
| Claim support /768 | 430 | 466 |
| Answerability /128 | **126** | 120 |

Support gains 36 decisions; answerability loses 6 (it is still third of the
14 observations on that axis). This phase does not enter the reading rule.

## Reading and next step

All three conditions of the rule are met: every case `ok`, TEST 657 ≥ 643,
and a worst per-pack loss of 2 ≤ 3. **The turintech IQ4_XS file is retained
as the compact D3 Flash for the 8 GB NVIDIA stack.** We do not need our own
imatrix build for now.

What this does not show:

- **GPU memory on the RTX 5060.** This run measures process RSS in unified
  memory on a Mac. The 8 GB budget (D3 Flash with LFM3 and BGE) still has to
  be measured with `nvidia-smi` on llama.cpp CUDA (#65).
- **CUDA behaviour.** IQ4_XS kernels differ between Metal and CUDA. A short
  answer-parity check against these archives belongs in the first NVIDIA run.
- **The card's own claim.** It reports 94.5% agreement with BF16 on 2,000
  decisions. No BF16 run was made here; the comparison is with the Q4_K_M only.

## Limits

One host (Apple M5 Pro, 64 GiB), one pass per pack. The Q4_K_M main passes are
the 1 November archives; the interleaved rounds put both files side by side on
3 December.
