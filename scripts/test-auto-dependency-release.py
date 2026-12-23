#!/usr/bin/env python3
"""Test the fail-closed dependency and workflow anchor contract without network writes."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import subprocess

from recipe_pins import workflow_anchor

spec = importlib.util.spec_from_file_location("auto", Path(__file__).with_name("auto-dependency-release.py"))
auto = importlib.util.module_from_spec(spec)
spec.loader.exec_module(auto)


class DependencyReleaseTests(unittest.TestCase):
    def test_manual_pin_unchanged(self):
        def missing(_):
            raise FileNotFoundError
        self.assertEqual(workflow_anchor(missing, "a"*40), "a"*40)

    def test_exact_anchor_binding(self):
        valid = {"schema": 1, "source_sha": "a"*40, "workflow_sha": "b"*40}
        self.assertEqual(workflow_anchor(lambda _: json.dumps(valid), "a"*40), "b"*40)
        for patch in ({"source_sha": "c"*40}, {"workflow_sha": "main"}, {"schema": 2}, {"unknown": True}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                workflow_anchor(lambda _: json.dumps(valid | patch), "a"*40)

    def test_workflow_content_mismatch_fails(self):
        with patch.object(auto, "git", return_value="c"*40):
            auto.verified_workflows(Path("."), "a"*40, "b"*40)
        with patch.object(auto, "git", side_effect=["a"*40, "b"*40]):
            with self.assertRaises(ValueError):
                auto.verified_workflows(Path("."), "a"*40, "b"*40)

    def test_replace_only_canonical_field(self):
        self.assertEqual(auto.replace_exact("old", "old", "new"), "new")
        for text in ("none", "old old"):
            with self.assertRaises(ValueError):
                auto.replace_exact(text, "old", "new")

    def test_requires_explicit_refresh_status(self):
        for status in ([], [{"context": "unrelated", "state": "success"}],
                       [{"context": "magicnet-dependencies", "state": "pending"}]):
            with patch.object(auto, "api", return_value={"statuses": status}):
                self.assertFalse(auto.status_verified("a"*40))
        with patch.object(auto, "api", return_value={"statuses": [{"context": "magicnet-dependencies", "state": "success"}]}):
            self.assertTrue(auto.status_verified("a"*40))


if __name__ == "__main__":
    unittest.main()

