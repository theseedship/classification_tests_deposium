# Compact D3 Flash (IQ4_XS, 4.9 GB) on llama.cpp Metal: protocol

**Fixed on 3 December 2026, before any dataset prediction by this file.**
Question: does a 4.9 GB D3 Flash GGUF keep the answers of the 6.6 GB
Q4_K_M on our nine closed-choice packs? The 8 GB NVIDIA target (RTX 5060) must
hold D3 Flash, LFM3-1.7B and the BGE reranker together. The ggml-org Q4_K_M
keeps attention, Gated DeltaNet and output weights in Q8_0 and does not leave
room for the other two models; an IQ4_XS file does. This compares quantized
files of the same model on the same engine, on the Mac first, before any use
on NVIDIA.

## Identities

- Model: [`turintech/d3-flash-Artemis-GGUF`](https://huggingface.co/turintech/d3-flash-Artemis-GGUF/tree/a6787028c49eb4008c2a0643478b298f7aeab653)
  at `a6787028`, `d3-flash-Artemis-IQ4_XS.gguf`, 4,873,185,728 bytes,
  SHA-256 `acfe5d1b…` (Hub LFS hash, checked after download), manifest
  [`profiles/d3-flash-iq4xs-artemis-assets.json`](../profiles/d3-flash-iq4xs-artemis-assets.json).
  The card declares it a quantization of `vllm-sr/d3-flash` (Apache-2.0); its
  self-reported agreement with BF16 (94.5% of 2,000 decisions, chosen on those
  decisions) is a claim, not a result here.
- Comparator: ggml-org `vllm-d3-flash-Q4_K_M.gguf` at `3d53d137`
  ([manifest](../profiles/d3-flash-q4-assets.json)), the published
  "D3 flash · Q4 direct Metal" row of 1 November
  ([protocol amendment](D3_SMALL_GGUF_GPU_PROTOCOL_20261101.md#amendment-1-november-2026-direct-d3-flash-q4-and-repeated-timing)).
  TEST counts in pack order below: 47, 62, 59, 59, 96, 32, 187, 49, 58
  (649/754). Uzu 0.7.7 (647/754) is reported beside it.
- Runtime: the same upstream llama.cpp `efe3626b` Metal build, input
  preparation helper and `scripts/run-upstream-native-pilot.py` as the
  comparator.

## Envelope and order

The existing `small-gguf-8g-v1` envelope (files of at most 6 GiB, 8 GiB
sampled RSS, 8 GiB host reserve, 4,096-token context, one request and one
question at a time, 1,200 s per phase); no code change. Native inputs are
prepared for this file by `scripts/prepare-native-inputs.py`. One phase at a
time, no other campaign on the host, in the order: facade-routing-v1, advanced,
complex; context-choice-v1, capability-choice-v1, physics-choice-v1;
passage-relevance-v2; facade-routing-hitl-v1 and -8opt-v1 (1,336 cases).

Then three interleaved timing rounds on context-choice-v1 and
facade-routing-v1, each round starting IQ4_XS and the Q4_K_M once (its
`d3-flash-q4-12g-v1` envelope and 1 November preparation), in alternating
order, with a fresh server per pass.

## Reading rule

Fixed now. Per pack and in total: correct / all and TEST, every non-`ok`
status, answers identical to the Q4_K_M archive case by case, median call
time, sampled RSS. The IQ4_XS file is **retained as the compact D3 Flash for
the 8 GB NVIDIA stack** only if every case returns `ok`, its summed TEST score
is at least 643 (649 minus 6, about 1%), and no pack loses more than 3 TEST
cases against the Q4_K_M. Otherwise the next candidate is our own IQ4_XS
with a decision imatrix, as planned in the engine survey. Speed is reported
from the interleaved rounds only and does not enter the rule.

## Reporting

Raw archives stay under ignored `results/`; only reviewed aggregates are
published. References are synthetic and agent-authored, pending human review.

## Amendment, 3 December 2026, after the reading and before any passage prediction

To publish the IQ4_XS file as a full observation in RESULTS.md beside the
Q4_K_M row, it also runs the passage-evidence phase that the Q4_K_M ran on
1 November: `passage-evidence-v1` (`35a8b898…`), test split, 128 pools and
728 calls through the same `--task passages` path, envelope
`small-gguf-8g-v1`. This phase does not enter the reading rule above, which is
already decided; it is reported beside the Q4_K_M's passage scores.
