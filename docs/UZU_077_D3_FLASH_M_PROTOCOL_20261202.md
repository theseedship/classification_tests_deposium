# D3 Flash 4-bit on Uzu 0.7.7: protocol

**Fixed on 2 December 2026, before any dataset prediction on Uzu 0.7.7.**
Question: does Mirai's D3 Flash pack on the current Uzu release (0.7.7, 1 December)
keep the answers measured on Uzu 0.6.15 on 1 November
([protocol](UZU_D3_FLASH_M_PROTOCOL_20261101.md),
[results](DEPLOYMENT_VARIANTS_RESULTS_20261101.md)), and is it faster? Between
the two dates Mirai changed both the engine (175 commits, among them attention,
DeltaNet prefill and GEMM work) and the pack format (the pack was migrated for
the lalamo 0.19 runtime on 13 November). Neither release loads the other's
pack, so this compares the two deployments, engine and pack together.

## Identities

- Pack: [`trymirai/d3-flash-M`](https://huggingface.co/trymirai/d3-flash-M/tree/0bc9039f2d6bbd0c2ae87ac8930ca07f7a2a0339)
  at `0bc9039f`, six files in
  [`profiles/d3-flash-m-uzu-0bc9039-assets.json`](../profiles/d3-flash-m-uzu-0bc9039-assets.json),
  each checked against the Hub's LFS or Git hash; weights SHA-256 `d40c3be1…`
  (4,295,291,064 bytes, 16 KiB more than `dcf55ac5…` at `86f617b6`). Tokenizer,
  chat template and the 255 decision codes are byte-identical to the
  1 November pack; `config.json` changes the codec layout
  (`output_parser_regex` and `end_of_thinking_tag` replaced by
  `response_format`, null here) and the decoder layer description.
- Runtime: the official Uzu/Mirai CLI **0.7.7** release binary
  (`mirai-aarch64-apple-darwin.tar.gz` `22305d68…`, executable `67c7c7dd…`),
  release commit `087e511bb7f2db6c992c421bdef5ded2a20d4d0d`.
  `deposium_bench/uzu_local.py` now pins two reviewed (release, pack) pairs,
  0.6.15 with `86f617b6` and 0.7.7 with `0bc9039f`, and refuses any other
  combination, so the 1 November archives stay verifiable.
- Input preparation: `native/uzu-preparation/main.rs` rebuilt by
  `scripts/build-uzu-preparation.py` against a clean checkout at the 0.7.7
  commit. `hanashi::decision` is byte-identical between the two releases; the
  helper only follows the codec type change, mapping
  `response_format.reasoning_pattern` to the parser regex as the 0.7.7 engine
  does.
- Served model ID: `pack-d3-flash-M`, read from `/v1/models` in a technical
  start with no dataset request (server banner `v0.7.7`).

## Envelope and order

Unchanged from 1 November: `scripts/run-uzu-pilot.py --execute`, 4,096
prepared tokens, one request and one question at a time, 30 s per call, 14 GiB
sampled group RSS, 8 GiB host reserve, `--no-prefix-cache`, the stock CLI
bootstrapping its catalogue at start. One phase at a time, no other campaign on
the host, in the 1 November order: facade-routing-v1, advanced, complex;
context-choice-v1, capability-choice-v1, physics-choice-v1;
passage-relevance-v2; facade-routing-hitl-v1 and -8opt-v1 (1,336 cases).

Then three interleaved timing rounds on context-choice-v1 and
facade-routing-v1, each round starting 0.6.15 (its own pack and preparation
receipts from 1 November) and 0.7.7 once, in alternating order, with a fresh
server per pass. Today's 0.6.15 passes also check that the old deployment still
gives its 1 November answers on this host.

## Reading rule

Fixed now. Per pack and in total: correct / all and TEST, answers identical
to the 0.6.15 archive case by case, median call time. 0.7.7 **replaces 0.6.15
as the Uzu row** of the results only if every case returns `ok`, its summed
TEST score over the nine packs is at least 0.6.15's (646/754) minus 3, and no
pack loses more than 2 TEST cases. The speed claim uses only the interleaved
rounds (median of round medians). Otherwise 0.7.7 is reported as a separate
observation and 0.6.15 stays the reference.

## Reporting

Raw archives stay under ignored `results/`; only reviewed aggregates are
published.
