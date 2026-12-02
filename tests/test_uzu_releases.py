"""Reviewed Uzu (release, pack) pairs stay consistent across the adapter, exporters and schema."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from deposium_bench import uzu_local as uzu  # noqa: E402


class UzuReleasePairs(unittest.TestCase):
    def test_both_releases_are_pinned_with_their_own_pack(self):
        self.assertEqual(uzu.RELEASES, {
            "d3d3a5b20a3de507522e1099457d1dae0243effb": "86f617b67e3f0ce02fe678c38801e2296a303777",
            "087e511bb7f2db6c992c421bdef5ded2a20d4d0d": "0bc9039f2d6bbd0c2ae87ac8930ca07f7a2a0339"})
        self.assertEqual(uzu.PACK_REVISION, uzu.RELEASES[uzu.UZU_REVISION])
        self.assertEqual(len(set(uzu.RELEASES.values())), len(uzu.RELEASES))

    def test_consolidated_campaigns_and_schema_use_the_same_pairs(self):
        spec = importlib.util.spec_from_file_location("consolidated", ROOT / "scripts/consolidated-campaigns.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.UZU_RELEASES, uzu.RELEASES)
        schema = (ROOT / "schemas/candidate-v1.schema.json").read_text()
        for pack in uzu.RELEASES.values():
            self.assertIn(pack, schema)

    def test_each_tracked_asset_manifest_matches_one_release(self):
        for name in ("d3-flash-m-uzu-assets.json", "d3-flash-m-uzu-0bc9039-assets.json"):
            manifest = json.loads((ROOT / "profiles" / name).read_text())
            self.assertEqual(manifest["repo_id"], uzu.PACK_REPO)
            self.assertIn(manifest["revision"], uzu.RELEASES.values())
            self.assertEqual({f["path"] for f in manifest["files"]}, uzu.REQUIRED_FILES)

    def test_profile_with_unreviewed_pack_revision_is_refused(self):
        with self.assertRaises(ValueError):
            uzu.validate_model_profile({"adapter": "uzu_systemone_local", "revision": "0" * 40,
                                        "model": {"repo_id": uzu.PACK_REPO, "credential_env": None}})


if __name__ == "__main__":
    unittest.main()
