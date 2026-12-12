"""Standard-library unit tests for scripts/render_cask.py.

No pytest dependency: run with ``python3 -m unittest discover -s tests -v``.
"""

from __future__ import annotations

import os
import re
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))

import render_cask as rc  # noqa: E402

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")
VERSION = "0.4.8"
ARM_SHA = "7b247602dba0ce98e17cc5e93cbc403701d2f49a32af01512df894fb43d98723"
INTEL_SHA = "9fda24c4fff107097a57b016ed9313b778a9edeb2fc63d79d7ab22763822c365"


def read_fixture(name: str) -> str:
    with open(os.path.join(FIXTURES, name), encoding="utf-8") as handle:
        return handle.read()


class ParseSha256SumsTests(unittest.TestCase):
    def test_extracts_both_dmg_digests(self) -> None:
        sums = rc.parse_sha256sums(read_fixture("SHA256SUMS"))
        self.assertEqual(
            sums.get(f"FarnaControl-{VERSION}-macos-arm64.dmg"), ARM_SHA
        )
        self.assertEqual(
            sums.get(f"FarnaControl-{VERSION}-macos-x86_64.dmg"), INTEL_SHA
        )

    def test_handles_binary_marker_and_blank_lines(self) -> None:
        text = (
            f"{ARM_SHA} *FarnaControl-{VERSION}-macos-arm64.dmg\n"
            "\n"
            f"{INTEL_SHA}  FarnaControl-{VERSION}-macos-x86_64.dmg\n"
        )
        sums = rc.parse_sha256sums(text)
        self.assertEqual(sums["FarnaControl-0.4.8-macos-arm64.dmg"], ARM_SHA)
        self.assertEqual(sums["FarnaControl-0.4.8-macos-x86_64.dmg"], INTEL_SHA)


class RenderCaskTests(unittest.TestCase):
    def test_render_matches_expected_cask_byte_for_byte(self) -> None:
        rendered = rc.render_cask(VERSION, ARM_SHA, INTEL_SHA)
        self.assertEqual(rendered, read_fixture("expected_cask.rb"))

    def test_matches_committed_cask(self) -> None:
        # Derive the inputs from the committed cask itself so a version bump
        # does not require editing this test. The invariant is that the
        # committed cask is exactly what the renderer produces for the version
        # and the two sha256 values it declares (arm first, intel second).
        committed_path = os.path.join(REPO_ROOT, "Casks", "farna-control.rb")
        with open(committed_path, encoding="utf-8") as handle:
            committed = handle.read()

        version_match = re.search(r'^\s*version "([^"]+)"', committed, re.MULTILINE)
        self.assertIsNotNone(version_match, "committed cask has no version line")
        assert version_match is not None  # narrowing for type checkers
        version = version_match.group(1)

        shas = re.findall(r'^\s*sha256 "([0-9a-f]{64})"', committed, re.MULTILINE)
        self.assertEqual(len(shas), 2, "committed cask must declare exactly two sha256 values")
        arm_sha, intel_sha = shas

        self.assertEqual(rc.render_cask(version, arm_sha, intel_sha), committed)

    def test_render_ends_with_trailing_newline(self) -> None:
        rendered = rc.render_cask(VERSION, ARM_SHA, INTEL_SHA)
        self.assertTrue(rendered.endswith("\n"))

    def test_rejects_malformed_version(self) -> None:
        with self.assertRaises(SystemExit) as ctx:
            rc.render_cask("0.4", ARM_SHA, INTEL_SHA)
        self.assertEqual(ctx.exception.code, 2)

    def test_rejects_malformed_arm_sha(self) -> None:
        with self.assertRaises(SystemExit) as ctx:
            rc.render_cask(VERSION, "not-a-sha", INTEL_SHA)
        self.assertEqual(ctx.exception.code, 2)

    def test_rejects_malformed_intel_sha(self) -> None:
        with self.assertRaises(SystemExit) as ctx:
            rc.render_cask(VERSION, ARM_SHA, "f" * 63)
        self.assertEqual(ctx.exception.code, 2)


class VersionTupleTests(unittest.TestCase):
    def test_version_tuple_ordering(self) -> None:
        self.assertEqual(rc.version_tuple("0.4.8"), (0, 4, 8))
        self.assertGreater(rc.version_tuple("0.5.0"), rc.version_tuple("0.4.8"))

    def test_version_tuple_rejects_bad_input(self) -> None:
        with self.assertRaises(ValueError):
            rc.version_tuple("1.2")


if __name__ == "__main__":
    unittest.main()
