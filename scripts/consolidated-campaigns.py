"""Normalize named public campaign aggregates for presentation; never infer/rescore."""
from __future__ import annotations

import hashlib
import math
import re

EVIDENCE = "docs/evidence/"
CLEF = EVIDENCE + "clef-flash-20261029/analysis.json"
PHYSICS = EVIDENCE + "physics-flash-20261029/analysis.json"
PASSAGE_D3 = EVIDENCE + "passage-flash-20261029/analysis.json"
PASSAGE_CLEF = EVIDENCE + "passage-clef-flash-20261029/analysis.json"
PASSAGE_CPU = EVIDENCE + "passage-cpu-20261015/analysis.json"
PASSAGE_JEV = EVIDENCE + "passage-jev-20261015/analysis.json"
# Rotation-0 passage choices of the macOS CPU rows (issue #52); same pools as the Flash/Clef campaigns.
PASSAGE_SMALL_CPU_REPORT = "PASSAGE_SMALL_CPU_RESULTS_20261031.md"
PASSAGE_SMALL_CPU = (("D3liteMacos", "D3 lite · macOS CPU", EVIDENCE + "passage-small-cpu-20261031/d3-lite.json", "profiles/d3-lite-macos-cpu.json"),
                     ("Vela03Macos", "Vela 2.0 0.3B · macOS CPU", EVIDENCE + "passage-small-cpu-20261031/vela2-03.json", "profiles/vela2-03-macos-cpu.json"),
                     ("D3nanoMacos", "D3 nano · macOS CPU", EVIDENCE + "passage-small-cpu-20261031/d3-nano.json", "profiles/d3-nano-macos-cpu.json"),
                     ("D3miniMacos", "D3 mini · macOS CPU", EVIDENCE + "passage-small-cpu-20261031/d3-mini.json", "profiles/d3-mini-macos-cpu.json"))
D3LITE_MACOS_CAPABILITY = EVIDENCE + "d3-lite-macos-20261030/capability.json"
D3LITE_MACOS_PHYSICS = EVIDENCE + "d3-lite-macos-20261030/physics.json"
D3LITE_MACOS_REPORT = "D3_LITE_MACOS_RESULTS_20261030.md"
VELA03_MACOS_CAPABILITY = EVIDENCE + "vela2-03-macos-20261030/capability.json"
VELA03_MACOS_PHYSICS = EVIDENCE + "vela2-03-macos-20261030/physics.json"
VELA03_MACOS_REPORT = "VELA2_03_MACOS_RESULTS_20261030.md"
# Attempt 001 (60 s per call, partial) stays published; the capability row uses the
# complete attempt 002 under the dated timeout amendment and its own profile.
D3NANO_MACOS_CAPABILITY = EVIDENCE + "d3-nano-macos-20261031/capability-002.json"
D3NANO_MACOS_CAPABILITY_PROFILE = "profiles/d3-nano-macos-cpu-capability.json"
D3NANO_MACOS_PHYSICS = EVIDENCE + "d3-nano-macos-20261031/physics.json"
D3NANO_MACOS_REPORT = "D3_NANO_MACOS_RESULTS_20261031.md"
D3MINI_MACOS_CAPABILITY = EVIDENCE + "d3-mini-macos-20261031/capability.json"
D3MINI_MACOS_CAPABILITY_PROFILE = "profiles/d3-mini-macos-cpu-capability.json"
D3MINI_MACOS_PHYSICS = EVIDENCE + "d3-mini-macos-20261031/physics.json"
D3MINI_MACOS_REPORT = "D3_MINI_MACOS_RESULTS_20261031.md"
# Small D3 GGUF Q8 models on Apple Metal (upstream llama.cpp); same weights as the macOS CPU rows.
GGUF_METAL_REPORT = "D3_SMALL_GGUF_METAL_RESULTS_20261101.md"
GGUF_METAL_PROTOCOL = "docs/D3_SMALL_GGUF_GPU_PROTOCOL_20261101.md"
GGUF_METAL = (("D3liteQ8Metal", "D3 lite · Q8 Metal", EVIDENCE + "d3-small-gguf-metal-20261101/d3-lite.json", "profiles/d3-lite-q8-assets.json"),
              ("D3nanoQ8Metal", "D3 nano · Q8 Metal", EVIDENCE + "d3-small-gguf-metal-20261101/d3-nano.json", "profiles/d3-nano-q8-assets.json"),
              ("D3miniQ8Metal", "D3 mini · Q8 Metal", EVIDENCE + "d3-small-gguf-metal-20261101/d3-mini.json", "profiles/d3-mini-q8-assets.json"))
GGUF_PIN = "efe3626b119ff81033e309c3ba07a770bef2c546"
# Deployment variants on the same Mac: D3 mini Q4 and D3 Flash Q4 on the same Metal runtime, and
# Mirai's 4-bit D3 Flash pack on Uzu (backend requested, not observed).
DEPLOYMENT_REPORT = "DEPLOYMENT_VARIANTS_RESULTS_20261101.md"
GGUF_VARIANTS = (("D3miniQ4Metal", "D3 mini · Q4 Metal", EVIDENCE + "deployment-variants-20261101/d3-mini-q4.json", "profiles/d3-mini-q4-assets.json"),
                 ("D3FlashQ4Metal", "D3 flash · Q4 direct Metal", EVIDENCE + "deployment-variants-20261101/d3-flash-q4.json", "profiles/d3-flash-q4-assets.json"))
# Compact D3 Flash (turintech IQ4_XS, 4.9 GB) on the same Metal runtime, 3 December 2026.
IQ4_PROTOCOL = "docs/D3_FLASH_IQ4XS_PROTOCOL_20261203.md"
IQ4_REPORT = "D3_FLASH_IQ4XS_RESULTS_20261203.md"
GGUF_IQ4 = (("D3FlashIQ4XSMetal", "D3 flash · IQ4_XS Metal", EVIDENCE + "d3-flash-iq4xs-20261203/d3-flash-iq4xs.json",
             "profiles/d3-flash-iq4xs-artemis-assets.json"),)
# Since 2 December 2026 the Uzu row is Uzu 0.7.7 with the migrated pack (same answers as 0.6.15 on
# 1,333/1,336 cases, ~48 ms slower per call); the llama.cpp variants keep their 1 November archives.
UZU = ("D3FlashMUzu", "D3 flash · 4-bit Uzu", EVIDENCE + "deployment-variants-20261202/uzu-d3-flash-m.json",
       "profiles/d3-flash-m-uzu-0bc9039-assets.json")
UZU_PROTOCOL = "docs/UZU_077_D3_FLASH_M_PROTOCOL_20261202.md"
UZU_REPORT = "UZU_077_D3_FLASH_M_RESULTS_20261202.md"
# Reviewed Uzu release commit -> d3-flash-M pack revision (same pairs as deposium_bench/uzu_local.py).
UZU_RELEASES = {"d3d3a5b20a3de507522e1099457d1dae0243effb": "86f617b67e3f0ce02fe678c38801e2296a303777",
                "087e511bb7f2db6c992c421bdef5ded2a20d4d0d": "0bc9039f2d6bbd0c2ae87ac8930ca07f7a2a0339"}
# Knowledgator GLiClass v4 2B and 9B on Apple MPS (BF16) through the shared engine, 11 November 2026.
GLICLASS_REPORT = "GLICLASS_V4_2B_RESULTS_20261111.md"
GLICLASS_PROTOCOL = "docs/GLICLASS_V4_2B_PROTOCOL_20261111.md"
GLICLASS_LOCK = "runtimes/gliclass/runtime.lock"
GLICLASS = (("GLiClass2BMps", "GLiClass v4 2B · BF16 MPS", "profiles/gliclass-v4-2b-assets.json",
             "profiles/gliclass-v4-2b-mps.json", EVIDENCE + "gliclass-v4-20261111/2b-"),
            ("GLiClass9BMps", "GLiClass v4 9B · BF16 MPS · all packs", "profiles/gliclass-v4-9b-assets.json",
             "profiles/gliclass-v4-9b-mps.json", EVIDENCE + "gliclass-v4-20261111/9b-"))
NEW_CONTEXT_IDS = ({"ClefFlashQ8", "D3FlashQ8Upstream", UZU[0]} | {obs for obs, *_ in GGUF_METAL}
                   | {obs for obs, *_ in GGUF_VARIANTS} | {obs for obs, *_ in GGUF_IQ4} | {obs for obs, *_ in GLICLASS})
STATUSES = {"ok", "missing", "unsupported", "error", "timeout", "abstain"}
DATASETS = {
    "context": "767e239c4d40573e0ffa0744bce0f6c6dfc5570604c1f02a6fae6138ea7d5616",
    "capability": "0b409a09bb5358b5c8d7574cbd330799511851a2acd90676e2f092f3d3c75eb0",
    "physics": "e21cd2e0f4e35465b56158ba1fa07c8d8203be81a969c6edf4b7630d2f0d7307",
    "passage": "35a8b8982d12959985218b5bc6e10e932ba30970bd7ab9a81c6f10d17a7fe476",
}


class Campaigns:
    def __init__(self, inputs, require):
        self.inputs, self.require = inputs, require

    def hash(self, value):
        self.require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value), "campaign: invalid hash")
        return value

    def counts(self, correct, scored, total, statuses, families=None):
        self.require(type(total) is int and total > 0, "campaign: zero denominator")
        self.require(all(type(n) is int and 0 <= n <= total for n in (correct, scored))
                     and correct <= scored, "campaign: invalid counts")
        self.require(set(statuses) == STATUSES and all(type(n) is int and n >= 0 for n in statuses.values())
                     and sum(statuses.values()) == total and scored == statuses["ok"] + statuses["abstain"],
                     "campaign: inconsistent statuses")
        if families is not None:
            self.require(type(families) is int and 0 < families <= total, "campaign: invalid families")
        return {"correct": correct, "scored": scored, "total": total,
                "statuses": dict(statuses), "families": families}

    def native_counts(self, value):
        c = self.counts(value["passed_cases"], value["scored_cases"], value["total_cases"],
                        value["counts_by_status"], value["independent_families"])
        splits = value["counts_by_split"]
        self.require(bool(splits) and set(splits) <= {"train", "calibration", "test"}, "campaign: invalid splits")
        c["by_split"] = {}
        for name, group in splits.items():
            numbers = [group[k] for k in ("passed_cases", "scored_cases", "total_cases")]
            self.require(all(type(n) is int for n in numbers) and 0 <= numbers[0] <= numbers[1] <= numbers[2],
                         "campaign: invalid split counts")
            c["by_split"][name] = dict(zip(("correct", "scored", "total"), numbers))
        self.require(all(sum(g[k] for g in c["by_split"].values()) == c[k]
                         for k in ("correct", "scored", "total")), "campaign: inconsistent split sums")
        return c

    def partition(self, parent, groups):
        self.require(bool(groups) and all(sum(g[k] for g in groups.values()) == parent[k]
                     for k in ("correct", "scored", "total")), "campaign: inconsistent group sums")
        self.require(all(sum(g["statuses"][s] for g in groups.values()) == parent["statuses"][s]
                         for s in STATUSES), "campaign: inconsistent group statuses")

    def stats(self, value, maximum):
        self.require(type(value["count"]) is int and 0 <= value["count"] <= maximum,
                     "campaign: invalid timing coverage")
        fields = [value[k] for k in ("min", "median", "p95", "max")]
        self.require(all((v is None if not value["count"] else
                         type(v) in (int, float) and math.isfinite(v) and v >= 0) for v in fields),
                     "campaign: invalid timing value")
        if value["count"]:
            self.require(fields[0] <= fields[1] <= fields[3] and fields[0] <= fields[2] <= fields[3],
                         "campaign: inconsistent timing range")
        return {k: value[k] for k in ("count", "min", "median", "p95", "max")}

    def native(self, path, schema, asset_path):
        data = self.inputs.load(path)
        self.require(data["schema_version"] == schema and data["reference_review"] == "agent_only_pending_human"
                     and data["execution_scope"] == "isolated_direct_upstream_llama_cpp_no_application_gateway",
                     "campaign: changed qualification")
        asset = self.inputs.load(asset_path)
        model = data["model"]
        repo = model.get("model_repo_id", model.get("repo_id"))
        revision = model.get("model_revision", model.get("revision"))
        weight = model.get("model_sha256") or model["files"][0]["sha256"]
        self.require(repo == asset["repo_id"] and revision == asset["revision"]
                     and weight == asset["files"][0]["sha256"], "campaign: model/asset identity mismatch")
        runtime = data["runtime"]
        self.require(runtime["repository"] == "https://github.com/ggml-org/llama.cpp.git"
                     and runtime["revision"] == "efe3626b119ff81033e309c3ba07a770bef2c546"
                     and runtime["requested_backend"] == "metal", "campaign: runtime identity mismatch")
        self.require(runtime["binary_sha256"] == "d6ec60cbb70b61572c0f33305b6839952445fa35b9ee2f1355b71216ab28ada1",
                     "campaign: runtime binary mismatch")
        return data, {"adapter": "systemone_local", "model_repo_id": repo, "model_revision": revision,
                      "model_assets_sha256": weight, "runtime": dict(runtime)}

    @staticmethod
    def lock_pins(text):
        """Exact `name==version` pins of a runtime lock; comments and blanks are ignored."""
        pins = {}
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            match = re.fullmatch(r"([A-Za-z0-9][A-Za-z0-9._-]*)==([A-Za-z0-9][A-Za-z0-9.+!_-]*)", line)
            if match is None:
                raise ValueError("campaign: unpinned runtime lock line")
            pins[re.sub(r"[-_.]+", "-", match[1]).lower()] = match[2]
        return pins

    def cpu(self, path, asset_path, lock_path, profile_path):
        """A CPU-worker pack campaign exported by scripts/export-cpu-pack-campaign.py."""
        data = self.inputs.load(path)
        device = "mps" if data["runtime"]["adapter"] == "gliclass" else "cpu"
        self.require(data["schema_version"] == "deposium.cpu-pack-campaign-public/v1"
                     and data["reference_review"] == "agent_only_pending_human"
                     and data["execution_scope"] == f"isolated_{device}_worker_no_application_gateway",
                     "campaign: changed CPU qualification")
        asset, model, runtime = self.inputs.load(asset_path), data["model"], data["runtime"]
        profile = self.inputs.load(profile_path)
        profile_adapter = profile["adapter"]
        self.require(model["model_repo_id"] == asset["repo_id"] and model["model_revision"] == asset["revision"]
                     and model["assets_manifest"] == asset_path, "campaign: CPU model/asset identity mismatch")
        lock_bytes = self.inputs.read(lock_path)
        lock = self.lock_pins(lock_bytes.decode("utf-8"))
        self.require(runtime["adapter"] in ("d3", "vela2", "gliclass") and runtime["adapter"] == profile_adapter
                     and runtime["device"] == device and runtime["runtime_lock"] == lock_path
                     and runtime["runtime_lock_sha256"] == hashlib.sha256(lock_bytes).hexdigest()
                     and runtime["profile"] == profile_path, "campaign: CPU runtime identity mismatch")
        # The aggregate's pins must be the lock's own values, not merely present.
        pins = runtime["pins"]
        self.require(isinstance(pins, dict) and {"python", "torch", "transformers", "tokenizers", "safetensors"} <= set(pins)
                     and all(lock.get(name) == version for name, version in pins.items()),
                     "campaign: CPU runtime pins differ from the referenced lock")
        self.require(profile["profile_id"] == runtime["profile_id"] and profile["revision"] == asset["revision"]
                     and profile["model"]["repo_id"] == asset["repo_id"], "campaign: CPU profile mismatch")
        return data, {"adapter": runtime["adapter"], "model_repo_id": asset["repo_id"], "model_revision": asset["revision"],
                      "model_assets_sha256": model["model_assets_sha256"],
                      "hashes": {"runtime_lock_sha256": runtime["runtime_lock_sha256"]},
                      "runtime": {k: runtime.get(k) for k in ("device", "platform", "pins", "runtime_lock_sha256", "loading_mode",
                                                              "dtype", "source_revision")}}

    def phase(self, data, name, task, observation, model, source, report, total, families):
        phase = data["phases"][name]
        count = self.native_counts(phase["counts"])
        self.require(count["total"] == total and count["families"] == families and count["scored"] > 0,
                     "campaign: wrong denominator or zero scored cases")
        splits = {"context": {"train": 36, "calibration": 30, "test": 66},
                  "capability": {"train": 48, "calibration": 48, "test": 96},
                  "physics": {"calibration": 12, "test": 36}}
        self.require({k: v["total"] for k, v in count["by_split"].items()} == splits[task],
                     "campaign: changed split denominators")
        self.require(phase["included_in_full_pack_quality_denominator"] is True,
                     "campaign: canary cannot enter quality table")
        identity = phase["identity"]
        self.require(identity["dataset_sha256"] == DATASETS[task], "campaign: mixed dataset")
        for key in ("raw_sha256", "outer_seal_sha256", "scorer_sha256", "analysis_sha256"):
            self.hash(identity[key])
        groups = {axis: {key: self.native_counts(value) for key, value in values.items()}
                  for axis, values in phase["groups"].items()}
        for values in groups.values():
            self.partition(count, values)
        for split, group in count["by_split"].items():
            self.require(all(groups["split"][split][k] == group[k] for k in ("correct", "scored", "total")),
                         "campaign: split views differ")
        backend = phase["actual_backend"]
        if backend["kind"] == "cpu":
            precision = (backend.get("backbone_dtype"), backend.get("readout_dtype"), backend.get("dtype"))
            self.require(backend["device"] == "cpu" and type(backend["threads"]) is int and backend["threads"] > 0
                         and precision in (("bfloat16", "float32", None), (None, None, "float32")),
                         "campaign: CPU worker identity not observed")
        elif backend["kind"] == "mps":
            self.require(backend["device"] == "mps" and backend["dtype"] == "bfloat16" and backend["attention"] == "eager"
                         and type(backend["threads"]) is int and backend["threads"] > 0,
                         "campaign: MPS worker identity not observed")
        elif backend["kind"] == "uzu":
            self.require(backend == {"kind": "uzu", "requested": "metal", "observed": None},
                         "campaign: Uzu backend claim changed")
        else:
            self.require(backend["kind"] == "metal" and backend["offloaded_layers"] == backend["total_layers"] > 0,
                         "campaign: Metal not observed")
        resource = phase["resources"]
        peak = resource.get("sampled_group_rss_peak_mib", resource.get("rss_peak_mib"))
        self.require(type(peak) in (int, float) and math.isfinite(peak) and peak >= 0
                     and resource["stop_reason"] is None, "campaign: invalid resource observation")
        return {"task": task, "observation": observation, "model": model, "counts": count, "groups": groups,
                "source": source, "report": report, "identity": dict(identity),
                "model_identity": {"model_repo_id": data["model"].get("model_repo_id", data["model"].get("repo_id")),
                                   "model_revision": data["model"].get("model_revision", data["model"].get("revision")),
                                   "model_assets_sha256": data["model"].get("model_sha256") or data["model"].get("model_assets_sha256")
                                   or data["model"].get("sha256") or data["model"].get("assets_sha256")
                                   or data["model"]["files"][0]["sha256"],
                                   "runtime": dict(data["runtime"])},
                "adapter_ms": self.stats(phase["latency_ms"], count["statuses"]["ok"]),
                "session_group_peak_rss_mib": peak,
                "gpu_allocated_peak_mib": resource.get("gpu_allocated_peak_mib"),
                "rss_scope": (resource.get("rss_scope") if backend["kind"] in ("cpu", "uzu", "mps") else
                              "Sampled owned process-group peak over fresh session startup, controls, warm-up and this pack; not total GPU memory")}

    def gguf(self, path, asset_path, observation):
        """A small GGUF model on a GPU backend exported by scripts/export-gguf-gpu-campaign.py."""
        data = self.inputs.load(path)
        asset, model, runtime = self.inputs.load(asset_path), data["model"], data["runtime"]
        self.require(data["schema_version"] == "deposium.gguf-gpu-campaign-public/v1" and data["label"] == observation
                     and data["protocol"] == (IQ4_PROTOCOL if observation == GGUF_IQ4[0][0] else GGUF_METAL_PROTOCOL),
                     f"campaign: GGUF export mismatch: {observation}")
        self.inputs.read(data["protocol"])
        self.require(model["repo_id"] == asset["repo_id"] and model["revision"] == asset["revision"]
                     and model["sha256"] == asset["files"][0]["sha256"] and model["assets_manifest"] == asset_path,
                     f"campaign: GGUF model/asset identity mismatch: {observation}")
        self.require(runtime["native_revision"] == GGUF_PIN and runtime["backend"] == "metal"
                     and runtime["decision_type"] == "vllm-d3" and self.hash(runtime["binary_sha256"]),
                     f"campaign: GGUF runtime identity mismatch: {observation}")
        return data, {"adapter": "systemone_local", "model_repo_id": asset["repo_id"], "model_revision": asset["revision"],
                      "model_assets_sha256": asset["files"][0]["sha256"],
                      "runtime": {k: runtime[k] for k in ("backend", "native_revision", "binary_sha256", "decision_type", "layers")}}

    def uzu(self, path, asset_path, observation):
        """Mirai's D3 Flash pack on the pinned Uzu release, exported by scripts/export-uzu-campaign.py."""
        data = self.inputs.load(path)
        asset, model, runtime = self.inputs.load(asset_path), data["model"], data["runtime"]
        self.require(data["schema_version"] == "deposium.uzu-campaign-public/v1" and data["label"] == observation
                     and data["protocol"] == UZU_PROTOCOL, f"campaign: Uzu export mismatch: {observation}")
        self.inputs.read(UZU_PROTOCOL)
        self.require(model["repo_id"] == asset["repo_id"] and model["revision"] == asset["revision"]
                     and model["assets_manifest"] == asset_path
                     and model["assets_sha256"] == hashlib.sha256(self.inputs.read(asset_path)).hexdigest()
                     and model["weights_sha256"] == asset["files"][0]["sha256"],
                     f"campaign: Uzu model/asset identity mismatch: {observation}")
        self.require(UZU_RELEASES.get(runtime["uzu_revision"]) == asset["revision"] and runtime["backend"] == "uzu"
                     and runtime["backend_requested"] == "metal" and runtime["backend_observed"] is None
                     and self.hash(runtime["binary_sha256"]), f"campaign: Uzu runtime identity mismatch: {observation}")
        return data, {"adapter": "uzu_local", "model_repo_id": asset["repo_id"], "model_revision": asset["revision"],
                      "model_assets_sha256": model["assets_sha256"],
                      "runtime": {k: runtime[k] for k in ("backend", "uzu_revision", "binary_sha256",
                                                          "backend_requested", "backend_observed", "egress_isolated")}}

    def context_row(self, phase, identity, meta):
        c, groups = phase["counts"], phase["groups"]
        for axis, expected in {"domain": {"documentary": 76, "mathematics": 28, "chemistry": 28},
                               "split": {"train": 36, "calibration": 30, "test": 66},
                               "language": {"fr": 66, "en": 66}, "difficulty": {"D1": 40, "D2": 40, "D3": 52}}.items():
            self.require({k: v["total"] for k, v in groups[axis].items()} == expected,
                         "campaign: context group denominator mismatch")
        for evidence in meta["evidence"] + [meta["model_size"]["source"]]:
            self.inputs.read(evidence["path"])
        self.require(meta["source_analysis"] == phase["source"], "campaign: metadata source mismatch")
        return {"id": phase["observation"], "metadata": meta, "identity": identity,
                "context": {"counts": c, "groups": groups,
                            "source": {**phase["identity"], "seal_sha256": phase["identity"]["outer_seal_sha256"]}},
                "tool_proposal": None, "tool_proposal_status": "not_run",
                "resources": {"adapter_ms": phase["adapter_ms"], "initialization_ms": None,
                              "worker_rss_mib": {"count": 0, "min": None, "median": None, "p95": None, "max": None},
                              "session_process_group_peak_rss_mib": phase["session_group_peak_rss_mib"],
                              "sampled_gpu_allocated_peak_mib": phase.get("gpu_allocated_peak_mib"),
                              "rss_scope": phase["rss_scope"]}}

    def passage_count(self, value):
        return self.counts(value["correct"], value["scored"], value["total"], value["statuses"], value["families"])

    def macro(self, score, count):
        classes = score["by_expected_label"]
        self.require(sum(v["total_decisions"] for v in classes.values()) == count["total"]
                     and sum(v["scored_decisions"] for v in classes.values()) == count["scored"],
                     "campaign: class denominators mismatch")
        values = [v["accuracy_scored"] for v in classes.values() if v["accuracy_scored"] is not None]
        self.require(all(type(v) in (int, float) and math.isfinite(v) and 0 <= v <= 1 for v in values),
                     "campaign: invalid class accuracy")
        macro = score["macro_accuracy_scored"]
        self.require((macro is None if not values else type(macro) in (int, float) and math.isfinite(macro)
                      and math.isclose(macro, sum(values) / len(values), abs_tol=1e-12)),
                     "campaign: inconsistent macro accuracy")
        self.require(math.isclose(sum((v["accuracy_scored"] or 0) * v["scored_decisions"]
                                      for v in classes.values()), count["correct"], abs_tol=1e-9),
                     "campaign: class correct counts mismatch")
        return macro

    def passage(self, path, schema, asset, observation, model, report):
        data, identity = self.native(path, schema, asset)
        sel = data["selection"]
        self.require(sel["sha256"] == DATASETS["passage"] and sel["split"] == "test"
                     and sel["rotation"] == 0 and sel["pools"] == 128 and sel["families"] == 8,
                     "campaign: passage selection mismatch")
        coverage = data["coverage"]
        self.require(coverage["physical_planned"] == 728 and coverage["logical_decisions"] == 1408
                     and type(coverage["physical_attempted"]) is int
                     and sum(coverage["physical_statuses"].values()) == coverage["physical_attempted"],
                     "campaign: physical/logical denominator mismatch")
        backend, resources = data["actual_backend"], data["resources"]
        self.require(backend["kind"] == "metal" and backend["offloaded_layers"] == backend["total_layers"] > 0,
                     "campaign: passage Metal not observed")
        self.require(type(resources["rss_peak_mib"]) in (int, float) and math.isfinite(resources["rss_peak_mib"])
                     and resources["rss_peak_mib"] >= 0, "campaign: invalid passage RSS")
        self.inputs.read("docs/" + report)
        rows = []
        for axis, total in (("relevance", 512), ("support", 768), ("answerability", 128)):
            item = data["axes"][axis]
            c = self.passage_count(item["counts"])
            self.require(c["total"] == total and c["families"] == 8, "campaign: passage axis denominator")
            groups = {name: {k: self.passage_count(v) for k, v in values.items()}
                      for name, values in item["groups"].items()}
            for values in groups.values():
                self.partition(c, values)
            confusion = item["confusion"]
            self.require(all(type(n) is int and n >= 0 for row in confusion.values() for n in row.values())
                         and sum(sum(r.values()) for r in confusion.values()) == c["total"]
                         and sum(r.get(label, 0) for label, r in confusion.items()) == c["correct"],
                         "campaign: inconsistent confusion matrix")
            self.require(c["statuses"] == coverage["logical_statuses"][axis], "campaign: axis coverage mismatch")
            rows.append({"task": "passage_" + axis, "observation": observation, "model": model, "counts": c,
                         "groups": groups, "macro_accuracy": self.macro(item, c),
                         "source": path, "report": report, "identity": {**identity, **data["source"]},
                         "physical_calls": item["distinct_physical_calls"],
                         "adapter_ms": self.stats(item["physical_adapter_ms"], item["distinct_physical_calls"]),
                         "session_group_peak_rss_mib": data["resources"]["rss_peak_mib"],
                         "rss_scope": "Sampled whole passage session, all axes including startup/controls/warm-up; not per-axis or total GPU allocation",
                         "confusion": confusion})
        return rows

    def legacy_score(self, score):
        total, scored = score["total_cases"], score["scored_cases"]
        metric = score["metrics"]["accuracy"]
        # Recover the integer numerator only when the published ratio supports it.
        numerator = score.get("accuracy_over_all", metric["mean_over_eligible_missing_zero"]) * total
        self.require(type(numerator) in (int, float) and math.isfinite(numerator)
                     and abs(numerator - round(numerator)) < 1e-9, "campaign: nonintegral legacy numerator")
        c = self.counts(round(numerator), scored, total, score["counts_by_status"], score["family_count"])
        self.require(metric["defined_cases"] == scored and metric["total_cases"] == total,
                     "campaign: legacy metric coverage mismatch")
        return c

    def load(self, metadata, capability):
        clef, ci = self.native(CLEF, "deposium.clef-flash-public/v1", "profiles/clef-flash-q8-assets.json")
        physics, di = self.native(PHYSICS, "deposium.physics-flash-public/v1", "profiles/d3-flash-q8-assets.json")
        new = [self.phase(clef, "context", "context", "ClefFlashQ8", "Clef Flash Q8 · direct Metal", CLEF,
                          "CLEF_FLASH_RESULTS_20261029.md", 132, 66),
               self.phase(physics, "fresh_context_anchor", "context", "D3FlashQ8Upstream", "D3 Flash Q8 · direct Metal",
                          PHYSICS, "PHYSICS_FLASH_RESULTS_20261029.md", 132, 66)]
        contexts = [self.context_row(p, identity, metadata[p["observation"]]) for p, identity in zip(new, (ci, di))]
        gguf_rows = []
        observation, model, source, asset_path = UZU
        data, identity = self.uzu(source, asset_path, observation)
        self.inputs.read("docs/" + UZU_REPORT)
        context = self.phase(data, "context", "context", observation, model, source, UZU_REPORT, 132, 66)
        contexts.append(self.context_row(context, identity, metadata[observation]))
        gguf_rows += [self.phase(data, pack, pack, observation, model, source, UZU_REPORT, total, families)
                      for pack, total, families in (("capability", 192, 48), ("physics", 48, 24))]
        for observation, model, source, asset_path, report in ([(*g, GGUF_METAL_REPORT) for g in GGUF_METAL]
                                                               + [(*g, DEPLOYMENT_REPORT) for g in GGUF_VARIANTS]
                                                               + [(*g, IQ4_REPORT) for g in GGUF_IQ4]):
            data, identity = self.gguf(source, asset_path, observation)
            self.inputs.read("docs/" + report)
            context = self.phase(data, "context", "context", observation, model, source, report, 132, 66)
            contexts.append(self.context_row(context, identity, metadata[observation]))
            gguf_rows += [self.phase(data, pack, pack, observation, model, source, report, total, families)
                          for pack, total, families in (("capability", 192, 48), ("physics", 48, 24))]
            passages = data["phases"]["passages"]
            self.require(passages["dataset_sha256"] == DATASETS["passage"] and passages["rotation"] == 0
                         and passages["split"] == "test", f"campaign: GGUF passage selection mismatch: {observation}")
            for axis, score in passages["choice_scores"].items():
                count = self.legacy_score(score)
                groups = {name: {key: self.legacy_score(value) for key, value in values.items()}
                          for name, values in score["by"].items()}
                for values in groups.values():
                    self.partition(count, values)
                gguf_rows.append({"task": "passage_" + axis, "observation": observation, "model": model, "counts": count,
                                  "groups": groups, "macro_accuracy": self.macro(score, count), "source": source,
                                  "report": report, "identity": identity})
        self.inputs.read(GLICLASS_PROTOCOL)
        self.inputs.read("docs/" + GLICLASS_REPORT)
        for observation, model, assets, profile, prefix in GLICLASS:
            data, identity = self.cpu(prefix + "context.json", assets, GLICLASS_LOCK, profile)
            context = self.phase(data, "context", "context", observation, model, prefix + "context.json", GLICLASS_REPORT, 132, 66)
            contexts.append(self.context_row(context, identity, metadata[observation]))
            for pack, total, families in (("capability", 192, 48), ("physics", 48, 24)):
                data, _ = self.cpu(prefix + pack + ".json", assets, GLICLASS_LOCK, profile)
                gguf_rows.append(self.phase(data, pack, pack, observation, model, prefix + pack + ".json",
                                            GLICLASS_REPORT, total, families))
        rows = [self.phase(clef, "capability", "capability", "ClefFlashQ8", "Clef Flash Q8 · direct Metal",
                           CLEF, "CLEF_FLASH_RESULTS_20261029.md", 192, 48),
                self.phase(clef, "physics", "physics", "ClefFlashQ8", "Clef Flash Q8 · direct Metal",
                           CLEF, "CLEF_FLASH_RESULTS_20261029.md", 48, 24),
                self.phase(physics, "physics", "physics", "D3FlashQ8Upstream", "D3 Flash Q8 · direct Metal",
                           PHYSICS, "PHYSICS_FLASH_RESULTS_20261029.md", 48, 24)]
        # (observation, model, assets, report, [(aggregate, pack, total, families, profile), ...])
        cpu_campaigns = (
            ("D3liteMacos", "D3 lite · macOS CPU", "profiles/d3-lite-assets.json", D3LITE_MACOS_REPORT,
             ((D3LITE_MACOS_CAPABILITY, "capability", 192, 48, "profiles/d3-lite-macos-cpu.json"),
              (D3LITE_MACOS_PHYSICS, "physics", 48, 24, "profiles/d3-lite-macos-cpu.json"))),
            ("Vela03Macos", "Vela 2.0 0.3B · macOS CPU", "profiles/vela2-03-assets.json", VELA03_MACOS_REPORT,
             ((VELA03_MACOS_CAPABILITY, "capability", 192, 48, "profiles/vela2-03-macos-cpu.json"),
              (VELA03_MACOS_PHYSICS, "physics", 48, 24, "profiles/vela2-03-macos-cpu.json"))),
            ("D3nanoMacos", "D3 nano · macOS CPU", "profiles/d3-nano-assets.json", D3NANO_MACOS_REPORT,
             ((D3NANO_MACOS_CAPABILITY, "capability", 192, 48, D3NANO_MACOS_CAPABILITY_PROFILE),
              (D3NANO_MACOS_PHYSICS, "physics", 48, 24, "profiles/d3-nano-macos-cpu.json"))),
            ("D3miniMacos", "D3 mini · macOS CPU", "profiles/d3-mini-assets.json", D3MINI_MACOS_REPORT,
             ((D3MINI_MACOS_CAPABILITY, "capability", 192, 48, D3MINI_MACOS_CAPABILITY_PROFILE),
              (D3MINI_MACOS_PHYSICS, "physics", 48, 24, "profiles/d3-mini-macos-cpu.json"))),
        )
        for observation, model, assets, report, packs in cpu_campaigns:
            self.inputs.read("docs/" + report)
            for path, pack, total, families, profile in packs:
                data, _ = self.cpu(path, assets, "runtimes/d3-macos/runtime.lock", profile)
                rows.append(self.phase(data, pack, pack, observation, model, path, report, total, families))
        cp = capability["phases"]["capability"]
        rows.append({"task": "capability", "observation": "D3FlashQ8", "model": "D3 Flash Q8 · gateway Metal",
                     "counts": cp["counts"], "groups": cp["groups"], "source": capability["source"],
                     "report": capability["report"], "identity": capability["identity"], "adapter_ms": cp["adapter_ms"],
                     "session_group_peak_rss_mib": cp["session_group_peak_rss_mib"], "rss_scope": cp["rss_scope"]})
        rows += self.passage(PASSAGE_D3, "deposium.passage-flash-public/v1", "profiles/d3-flash-q8-assets.json",
                             "D3FlashQ8Upstream", "D3 Flash Q8 · direct Metal", "PASSAGE_FLASH_RESULTS_20261029.md")
        rows += self.passage(PASSAGE_CLEF, "deposium.passage-clef-flash-public/v1", "profiles/clef-flash-q8-assets.json",
                             "ClefFlashQ8", "Clef Flash Q8 · direct Metal", "PASSAGE_CLEF_RESULTS_20261029.md")
        cpu = self.inputs.load(PASSAGE_CPU)
        self.require(cpu["dataset_sha256"] == DATASETS["passage"] and cpu["cases"] == 128
                     and cpu["rotation"] == 0 and cpu["split"] == "test", "campaign: historical passage selection")
        jev = self.inputs.load(PASSAGE_JEV)
        self.require(jev["dataset_sha256"] == DATASETS["passage"] and jev["cases"] == 512
                     and jev["rotations"] == [0, 1, 2, 3], "campaign: Jev rotation selection")
        for model, obs, source, report, scores in (
            ("D3-lite · CPU", "D3lite", PASSAGE_CPU, "PASSAGE_CPU_RESULTS_20261015.md", cpu["choice_scores"]),
            ("Jev 1.14 · API", "Jev114", PASSAGE_JEV, "PASSAGE_JEV_RESULTS_20261015.md",
             {k: jev["original_rotation_zero"][k + "_scores"] for k in ("support", "answerability")}),
        ):
            self.inputs.read("docs/" + report)
            for axis, score in scores.items():
                count = self.legacy_score(score)
                groups = {name: {key: self.legacy_score(value) for key, value in values.items()}
                          for name, values in score["by"].items()}
                for values in groups.values():
                    self.partition(count, values)
                rows.append({"task": "passage_" + axis, "observation": obs, "model": model, "counts": count,
                             "groups": groups, "macro_accuracy": self.macro(score, count),
                             "source": source, "report": report, "identity": cpu["choice_model"] if obs == "D3lite" else
                     {k: jev["jev_http"][k] for k in ("adapter", "adapter_sha256", "identity_sha256", "profile_sha256", "returned_model")}})
        for obs, model, source, profile in PASSAGE_SMALL_CPU:
            data = self.inputs.load(source)
            self.require(data.get("schema_version") == "deposium.passage-cpu-public/v1" and data["label"] == obs
                         and data["dataset_sha256"] == DATASETS["passage"] and data["cases"] == 128
                         and data["rotation"] == 0 and data["split"] == "test" and data["choice_model"]["profile"] == profile,
                         f"campaign: small-CPU passage export mismatch: {obs}")
            # Only source-verified complete runs are published rows; an archive sealed incomplete
            # (for example bench_source_changed) stays out of every view, even with all decisions scored.
            self.require(data["completion_status"] == "complete" and data["stop_reason"] is None,
                         f"campaign: small-CPU passage export is not a complete verified run: {obs}")
            self.inputs.read(profile)
            self.inputs.read("docs/" + PASSAGE_SMALL_CPU_REPORT)
            for axis, score in data["choice_scores"].items():
                count = self.legacy_score(score)
                groups = {name: {key: self.legacy_score(value) for key, value in values.items()}
                          for name, values in score["by"].items()}
                for values in groups.values():
                    self.partition(count, values)
                rows.append({"task": "passage_" + axis, "observation": obs, "model": model, "counts": count,
                             "groups": groups, "macro_accuracy": self.macro(score, count), "source": source,
                             "report": PASSAGE_SMALL_CPU_REPORT, "identity": data["choice_model"]})
        rows += gguf_rows
        # The Jev relevance export repeats decisions over four rotations: never put 2048 in the 512-choice ranking.
        rows.append({"task": "passage_relevance_four_rotations", "observation": "Jev114", "model": "Jev 1.14 · API",
                     "counts": self.legacy_score(jev["relevance_scores"]),
                     "groups": {name: {key: self.legacy_score(value) for key, value in values.items()}
                                for name, values in jev["relevance_scores"]["by"].items()},
                     "macro_accuracy": self.macro(jev["relevance_scores"], self.legacy_score(jev["relevance_scores"])),
                     "source": PASSAGE_JEV, "report": "PASSAGE_JEV_RESULTS_20261015.md", "identity": {}})
        for row in rows:
            c = row["counts"]
            row["status"] = "complete" if c["scored"] == c["total"] else "partial" if c["scored"] else "not_run"
            peers = [r for r in rows if r["task"] == row["task"] and r["counts"]["total"] == c["total"]
                     and r["counts"]["scored"] == r["counts"]["total"]]
            row["rank_all"] = 1 + sum(r["counts"]["correct"] > c["correct"] for r in peers) if row["status"] == "complete" else None
            if row["task"] == "passage_relevance_four_rotations":
                row["rank_all"] = None
            test = c.get("by_split", {}).get("test")
            row["rank_test"] = (1 + sum(r["counts"]["by_split"]["test"]["correct"] > test["correct"] for r in peers)
                                if test and row["status"] == "complete" else None)
        return contexts, sorted(rows, key=lambda r: (r["task"], r["rank_all"] or 999, r["observation"]))
