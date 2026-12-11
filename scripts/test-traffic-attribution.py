#!/usr/bin/env python3
"""Exercise the documented offline CLI with synthetic aggregates only."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).with_name("traffic-attribution.py")


def row(local="forwarded", egress="domestic_direct", **updates):
    return dict(local_path=local, egress=egress, connections=1,
                upload_bytes=100, download_bytes=200, **updates)


class AttributionTests(unittest.TestCase):
    def run_cli(self, samples=None, tun_bytes=900, raw=None):
        payload = json.dumps(dict(schema=1, tun_bytes=tun_bytes, samples=samples or []))
        return subprocess.run([sys.executable, str(SCRIPT)], input=raw or payload,
                              text=True, capture_output=True, timeout=5)

    def report(self, samples=None, tun_bytes=900):
        result = self.run_cli(samples, tun_bytes)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        return json.loads(result.stdout)

    def reject(self, samples=None, raw=None):
        result = self.run_cli(samples, raw=raw)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertEqual(json.loads(result.stderr)["error"], "invalid_aggregate")
        self.assertNotIn("private", result.stderr)

    def test_forwarded_domestic_direct_does_not_become_proxy(self):
        result = self.report([row()])
        self.assertEqual(result["local_path"]["forwarded"]["upload_bytes"], 100)
        self.assertEqual(result["egress"]["domestic_direct"]["upload_bytes"], 100)
        self.assertEqual(result["egress"]["proxy"]["connections"], 0)
        self.assertEqual(result["totals"]["upload_bytes"], 100)
        self.assertEqual(result["upload_slow_cause"], "unknown")

    def test_documented_synthetic_fixture_through_cli(self):
        fixture = SCRIPT.parent.parent / "docs/evidence/traffic-attribution-synthetic.json"
        result = self.run_cli(raw=fixture.read_text())
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["local_path"]["forwarded"]["upload_bytes"], 1000)
        self.assertEqual(report["egress"]["domestic_direct"]["upload_bytes"], 900)
        self.assertEqual(report["egress"]["proxy"]["upload_bytes"], 100)
        self.assertEqual(report["totals"]["upload_bytes"], 1050)
        self.assertEqual(report["egress_evidence"], "partial")

    def test_tun_alone_cannot_attribute_egress(self):
        result = self.report(tun_bytes=900000)
        self.assertEqual(result["egress_evidence"], "unknown")
        self.assertEqual(result["totals"]["upload_bytes"], 0)
        self.assertEqual(result["egress"]["proxy"]["upload_bytes"], 0)

    def test_mixed_paths_and_unknown_remain_separate(self):
        result = self.report([row(), row(egress="proxy"),
                              row(local="bypassed", egress="other_direct"),
                              row(local="unknown", egress="unknown")], tun_bytes=None)
        self.assertEqual(result["totals"]["connections"], 4)
        self.assertEqual(result["local_path"]["forwarded"]["connections"], 2)
        self.assertEqual(result["egress_evidence"], "partial")
        self.assertIsNone(result["tun_bytes"])
        self.assertEqual(result["coverage"], "supplied_aggregates_only")

    def test_identifiers_and_unrecognized_attribution_are_rejected(self):
        for fields in ({"domain": "private.example"}, {"ip": "private"},
                       {"token": "private"}, {"egress": "private-node"},
                       {"local_path": ["private"]}):
            with self.subTest(fields=fields):
                self.reject([dict(row(), **fields)])

    def test_counts_are_strict_and_bounded(self):
        for value in (-1, True, 1.5, "10", None, 2**53):
            with self.subTest(value=value):
                self.reject([dict(row(), upload_bytes=value)])
        self.reject([dict(row(), connections=0)])
        self.reject([dict(row(), upload_bytes=2**53 - 1), row(egress="proxy")])
        self.reject([row(), row()])

    def test_bad_json_duplicate_keys_and_input_limit(self):
        for raw in ('{"schema":1,"schema":1}', 'private', '[' * 2000,
                    ' ' * 65537, '{"private":"secret"}',
                    '{"schema":true,"tun_bytes":null,"samples":[]}'):
            with self.subTest(raw=raw[:30]):
                self.reject(raw=raw)


if __name__ == "__main__":
    unittest.main()
