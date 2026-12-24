"""Standard-library tests for Formula/farna-verifier.rb.

The tap has no Ruby dependency in CI's Python job, so the formula is checked
statically: its platform URLs and digests are compared against the published
``verifier_SHA256SUMS`` fixture, and its structure is inspected as text.

Run with ``python3 -m unittest discover -s tests -v``.
"""

from __future__ import annotations

import os
import re
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))

import render_cask as rc  # noqa: E402

FORMULA_PATH = os.path.join(REPO_ROOT, "Formula", "farna-verifier.rb")
FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")
VERSION = "1.2.0"
RELEASE_PREFIX = (
    "https://github.com/farnalabs/farna-control/releases/download/verifier-v1.2.0/"
)


def read_formula() -> str:
    with open(FORMULA_PATH, encoding="utf-8") as handle:
        return handle.read()


def parse_platforms(text: str) -> dict[str, dict[str, str]]:
    """Map each active on_* platform block stack to its url and sha256."""
    stack: list[str] = []
    platforms: dict[str, dict[str, str]] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line == "end":
            if stack:
                stack.pop()
            continue
        if line.endswith(" do") or re.match(r"^(def|class)\s", line):
            token = line.split()[0]
            stack.append(token)
            continue
        platform = "/".join(part for part in stack if part.startswith("on_"))
        url_match = re.match(r'^url "([^"]+)"$', line)
        if url_match and platform:
            platforms.setdefault(platform, {})["url"] = url_match.group(1)
        sha_match = re.match(r'^sha256 "([0-9a-f]{64})"$', line)
        if sha_match and platform:
            platforms.setdefault(platform, {})["sha256"] = sha_match.group(1)
    return platforms


class FarnaVerifierFormulaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.formula = read_formula()
        fixture_path = os.path.join(FIXTURES, "verifier_SHA256SUMS")
        with open(fixture_path, encoding="utf-8") as handle:
            self.sums = rc.parse_sha256sums(handle.read())

    def test_declares_version_desc_homepage_and_class(self) -> None:
        self.assertIn("class FarnaVerifier < Formula", self.formula)
        self.assertRegex(self.formula, r'(?m)^\s*version "1\.2\.0"$')
        self.assertRegex(self.formula, r'(?m)^\s*desc "[^"]+"$')
        self.assertRegex(
            self.formula,
            r'(?m)^\s*homepage "https://farna\.dev/verifier/"$',
        )

    def test_livecheck_matches_verifier_tags(self) -> None:
        self.assertIn('url "https://github.com/farnalabs/farna-control/releases"', self.formula)
        self.assertIn(r"regex(/verifier-v?(\d+(?:\.\d+)+)/i)", self.formula)
        self.assertIn("strategy :page_match", self.formula)

    def test_each_platform_url_and_sha256_match_published_sums(self) -> None:
        expected = {
            "on_macos/on_arm": "macos-arm64",
            "on_macos/on_intel": "macos-x64",
            "on_linux/on_arm": "linux-arm64",
            "on_linux/on_intel": "linux-x86_64",
        }
        platforms = parse_platforms(self.formula)
        self.assertEqual(set(platforms), set(expected))
        for platform, suffix in expected.items():
            asset = f"farna-verifier-{VERSION}-{suffix}"
            with self.subTest(platform=platform):
                url = platforms[platform].get("url", "").replace(
                    "#{version}", VERSION
                )
                self.assertEqual(url, f"{RELEASE_PREFIX}{asset}")
                self.assertEqual(
                    platforms[platform].get("sha256"), self.sums[asset]
                )

    def test_install_renames_each_asset_to_farna_verifier(self) -> None:
        for asset in (
            "farna-verifier-#{version}-macos-arm64",
            "farna-verifier-#{version}-macos-x64",
            "farna-verifier-#{version}-linux-arm64",
            "farna-verifier-#{version}-linux-x86_64",
        ):
            with self.subTest(asset=asset):
                self.assertIn(f'bin.install "{asset}" => "farna-verifier"', self.formula)

    def test_does_not_use_cask_only_keywords(self) -> None:
        self.assertNotIn("cask ", self.formula)
        self.assertNotIn("app ", self.formula)
        self.assertNotIn("zap ", self.formula)
        self.assertNotIn("depends_on :macos", self.formula)


if __name__ == "__main__":
    unittest.main()
