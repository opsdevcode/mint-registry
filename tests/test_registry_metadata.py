#!/usr/bin/env python3
"""Community registry metadata validation. No network, no install."""

from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys_path = ROOT / "scripts"
import sys

sys.path.insert(0, str(sys_path))
from registry_metadata import validate_metadata  # noqa: E402

METADATA = ROOT / "records" / "metadata-v1.json"
RECORDS = ROOT / "records" / "v0.json"
FIXTURES = ROOT / "tests" / "fixtures"


class RegistryMetadataTests(unittest.TestCase):
    def setUp(self) -> None:
        self.metadata = json.loads(METADATA.read_text(encoding="utf-8"))
        self.records = json.loads(RECORDS.read_text(encoding="utf-8"))

    def test_live_metadata_passes(self) -> None:
        errors = validate_metadata(self.metadata, self.records)
        self.assertEqual(errors, [])

    def test_rejects_digest_mismatch(self) -> None:
        meta = copy.deepcopy(self.metadata)
        meta["artifacts"][0]["conformance"]["boundDigest"] = (
            "sha256:ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
        )
        errors = validate_metadata(meta, self.records)
        self.assertTrue(any("boundDigest mismatch" in err for err in errors))

    def test_rejects_spoofed_publisher_owner(self) -> None:
        meta = copy.deepcopy(self.metadata)
        for pub in meta["publishers"]:
            if pub["id"] == "publisher:opsdevcode":
                pub["github"] = "not-the-real-owner"
        errors = validate_metadata(meta, self.records)
        self.assertTrue(any("spoofed ownership" in err for err in errors))

    def test_rejects_unsupported_protocol_version(self) -> None:
        meta = copy.deepcopy(self.metadata)
        meta["protocolVersion"] = "99"
        errors = validate_metadata(meta, self.records)
        self.assertTrue(any("unsupported protocolVersion" in err for err in errors))

    def test_rejects_unsupported_mint_protocol(self) -> None:
        meta = copy.deepcopy(self.metadata)
        meta["artifacts"][0]["targetSystem"]["mintProtocol"] = "v99"
        errors = validate_metadata(meta, self.records)
        self.assertTrue(any("unsupported mintProtocol" in err for err in errors))

    def test_synthetic_fixture_not_in_catalog(self) -> None:
        ids = {a["identity"] for a in self.metadata["artifacts"]}
        catalog = {i["identity"] for i in self.records["integrations"]}
        synthetic = ids - catalog
        self.assertIn("synthetic.community.submit_drill", synthetic)
        errors = validate_metadata(self.metadata, self.records)
        self.assertEqual(errors, [])

    def test_index_points_at_metadata(self) -> None:
        index = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))
        self.assertEqual(index["metadataSchema"], "mint.registry-metadata/v1")
        self.assertEqual(index["metadata"], "records/metadata-v1.json")

    def test_support_and_sponsor_are_distinct_fields(self) -> None:
        drill = next(
            a
            for a in self.metadata["artifacts"]
            if a["identity"] == "synthetic.community.submit_drill"
        )
        self.assertIsNotNone(drill.get("sponsor"))
        self.assertIn("company", drill["support"])
        self.assertNotEqual(drill["support"]["company"], drill["sponsor"]["company"])

    def test_ci_never_installs_plugins(self) -> None:
        ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        lowered = ci.lower()
        self.assertNotIn("pip install", lowered)
        self.assertNotIn("wheel", lowered)
        self.assertIn("validate.py", ci)


if __name__ == "__main__":
    unittest.main()