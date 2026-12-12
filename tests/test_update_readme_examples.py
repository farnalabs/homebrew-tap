"""Standard-library unit tests for scripts/update_readme_examples.py.

No pytest dependency: run with ``python3 -m unittest discover -s tests -v``.
"""

from __future__ import annotations

import os
import re
import shutil
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))

import update_readme_examples as up  # noqa: E402

README_PATH = os.path.join(REPO_ROOT, "README.md")
CASK_PATH = os.path.join(REPO_ROOT, "Casks", "farna-control.rb")

# Two far-apart, valid versions used to force a deterministic stale-then-fresh
# check cycle without depending on what the committed README currently pins.
STALE_VERSION = "8.8.8"
FRESH_VERSION = "9.9.9"
ARM_SHA = "2679a62fee1b7f3ffe0379531d28e95262a3a658c33eab14cfa9326eaf9d91f6"
INTEL_SHA = "c64d25cd388a716e3de7af8dea9e44681b0d8810834b6d1a19defa0ac5e992a3"


def copy_readme(destination: str) -> str:
    target = os.path.join(destination, "README.md")
    shutil.copyfile(README_PATH, target)
    return target


def run(args: list[str]) -> int:
    return up.main(args)


class UpdateReadmeExamplesTests(unittest.TestCase):
    def test_updates_both_example_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = copy_readme(tmp)
            code = run(
                [
                    "--version", "0.4.9",
                    "--arm-sha", ARM_SHA,
                    "--intel-sha", INTEL_SHA,
                    "--path", path,
                ]
            )
            self.assertEqual(code, 0)

            with open(path, encoding="utf-8", newline="") as handle:
                updated = handle.read()

            self.assertEqual(updated.count("--version 0.4.9"), 2)
            self.assertEqual(updated.count(ARM_SHA), 2)
            self.assertEqual(updated.count(INTEL_SHA), 2)
            self.assertNotIn("--version 0.4.8", updated)

    def test_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = copy_readme(tmp)
            args = [
                "--version", "0.4.9",
                "--arm-sha", ARM_SHA,
                "--intel-sha", INTEL_SHA,
                "--path", path,
            ]
            self.assertEqual(run(args), 0)
            with open(path, "rb") as handle:
                first = handle.read()

            self.assertEqual(run(args), 0)
            with open(path, "rb") as handle:
                second = handle.read()

            self.assertEqual(first, second)

    def test_check_exits_1_when_stale_then_0_after_update(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = copy_readme(tmp)

            # Normalise to a known state first, then check against a version
            # that cannot match, so the assertion never depends on the
            # committed README's current version.
            self.assertEqual(
                run(["--version", STALE_VERSION, "--arm-sha", ARM_SHA,
                     "--intel-sha", INTEL_SHA, "--path", path]),
                0,
            )

            stale = run(
                ["--version", FRESH_VERSION, "--arm-sha", ARM_SHA,
                 "--intel-sha", INTEL_SHA, "--check", "--path", path]
            )
            self.assertEqual(stale, 1)

            self.assertEqual(
                run(["--version", FRESH_VERSION, "--arm-sha", ARM_SHA,
                     "--intel-sha", INTEL_SHA, "--path", path]),
                0,
            )
            fresh = run(
                ["--version", FRESH_VERSION, "--arm-sha", ARM_SHA,
                 "--intel-sha", INTEL_SHA, "--check", "--path", path]
            )
            self.assertEqual(fresh, 0)

    def test_missing_development_section_exits_2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "README.md")
            with open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write("# Title\n\n## Install\n\nbody\n")

            with self.assertRaises(SystemExit) as ctx:
                run(["--version", "0.4.9", "--arm-sha", ARM_SHA,
                     "--intel-sha", INTEL_SHA, "--path", path])
            self.assertEqual(ctx.exception.code, 2)

    def test_malformed_version_exits_2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = copy_readme(tmp)
            with self.assertRaises(SystemExit) as ctx:
                run(["--version", "0.4", "--arm-sha", ARM_SHA,
                     "--intel-sha", INTEL_SHA, "--path", path])
            self.assertEqual(ctx.exception.code, 2)

    def test_malformed_sha_exits_2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = copy_readme(tmp)
            for bad_args in (
                ["--version", "0.4.9", "--arm-sha", "not-a-sha",
                 "--intel-sha", INTEL_SHA],
                ["--version", "0.4.9", "--arm-sha", ARM_SHA,
                 "--intel-sha", "f" * 63],
            ):
                with self.subTest(args=bad_args):
                    with self.assertRaises(SystemExit) as ctx:
                        run(bad_args + ["--path", path])
                    self.assertEqual(ctx.exception.code, 2)


class CommittedReadmeMatchesCaskTests(unittest.TestCase):
    def test_committed_readme_matches_committed_cask(self) -> None:
        # Derive the cask's version and two digests from the committed cask,
        # exactly as tests/test_render_cask.py does, so the guard survives a
        # bump. If the README examples drift from the cask, --check exits 1.
        with open(CASK_PATH, encoding="utf-8") as handle:
            committed = handle.read()

        version_match = re.search(r'^\s*version "([^"]+)"', committed, re.MULTILINE)
        self.assertIsNotNone(version_match, "committed cask has no version line")
        assert version_match is not None
        version = version_match.group(1)

        shas = re.findall(r'^\s*sha256 "([0-9a-f]{64})"', committed, re.MULTILINE)
        self.assertEqual(len(shas), 2, "committed cask must declare exactly two sha256 values")
        arm_sha, intel_sha = shas

        result = run(
            ["--version", version, "--arm-sha", arm_sha,
             "--intel-sha", intel_sha, "--check",
             "--path", README_PATH]
        )
        self.assertEqual(result, 0)


if __name__ == "__main__":
    unittest.main()
