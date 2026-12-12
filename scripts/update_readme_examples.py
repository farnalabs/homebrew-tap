#!/usr/bin/env python3
"""Keep the README Development examples in step with the committed cask.

Rewrites the two runnable examples in the README's ``## Development`` section
from a release version and two DMG digests, and can check them.

Stdlib only. Version and digest validation is reused from ``render_cask`` so
the README examples accept exactly what the cask renderer accepts.

Invalid input, a missing ``## Development`` section, or an example that does
not occur exactly twice in that section fails loudly: a clear message on
stderr and exit code 2, and nothing is written.
"""

from __future__ import annotations

import argparse
import os
import re
import sys

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPTS_DIR)
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import render_cask  # noqa: E402

DEFAULT_README_PATH = os.path.join(REPO_ROOT, "README.md")

SECTION_HEADING = "## Development"
VERSION_EXAMPLE_RE = re.compile(r"(--version\s+)\d+\.\d+\.\d+")
ARM_EXAMPLE_RE = re.compile(r"(--arm-sha\s+)[0-9a-f]{64}")
INTEL_EXAMPLE_RE = re.compile(r"(--intel-sha\s+)[0-9a-f]{64}")


def fail(message: str) -> "None":
    print(f"update_readme_examples.py: error: {message}", file=sys.stderr)
    raise SystemExit(2)


def read_text(path: str) -> str:
    try:
        with open(path, encoding="utf-8", newline="") as handle:
            return handle.read()
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")


def write_text(path: str, text: str) -> None:
    try:
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
    except OSError as exc:
        fail(f"cannot write {path}: {exc}")


def locate_section(lines: list[str]) -> tuple[int, int]:
    """Return the [start, end) line range of the Development section.

    ``start`` is the line that is exactly ``## Development``; ``end`` is the
    next line that starts with ``## `` (or the end of the file).
    """
    start = None
    for index, line in enumerate(lines):
        if line.rstrip("\r\n") == SECTION_HEADING:
            start = index
            break
    if start is None:
        fail(f"README has no '{SECTION_HEADING}' section")

    end = len(lines)
    for index in range(start + 1, len(lines)):
        if lines[index].startswith("## "):
            end = index
            break
    return start, end


def rewrite_section(section: str, version: str, arm_sha: str, intel_sha: str) -> str:
    """Replace both examples of each flag; fail unless each occurs exactly twice."""
    updated, version_count = VERSION_EXAMPLE_RE.subn(rf"\g<1>{version}", section)
    updated, arm_count = ARM_EXAMPLE_RE.subn(rf"\g<1>{arm_sha}", updated)
    updated, intel_count = INTEL_EXAMPLE_RE.subn(rf"\g<1>{intel_sha}", updated)
    if version_count != 2 or arm_count != 2 or intel_count != 2:
        fail(
            "expected exactly 2 of each example in the "
            f"'{SECTION_HEADING}' section but found "
            f"--version={version_count}, --arm-sha={arm_count}, "
            f"--intel-sha={intel_count}"
        )
    return updated


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Update the README Development examples from a version and two digests."
    )
    parser.add_argument("--version", required=True, help="release version, e.g. 0.4.9")
    parser.add_argument("--arm-sha", required=True, help="sha256 of the macos-arm64 DMG")
    parser.add_argument("--intel-sha", required=True, help="sha256 of the macos-x86_64 DMG")
    parser.add_argument(
        "--check",
        action="store_true",
        help="report whether the examples are stale (exit 1 if stale, 0 if current)",
    )
    parser.add_argument(
        "--path",
        default=DEFAULT_README_PATH,
        help=f"README path to read/rewrite (default: {DEFAULT_README_PATH})",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    # Reuse the cask renderer's validation so both scripts accept the same
    # inputs. Bad input exits 2 before anything is read or written.
    render_cask.validate_version(args.version)
    render_cask.validate_sha(args.arm_sha, "arm")
    render_cask.validate_sha(args.intel_sha, "intel")

    existing = read_text(args.path)
    lines = existing.splitlines(keepends=True)
    start, end = locate_section(lines)

    before = "".join(lines[:start])
    section = "".join(lines[start:end])
    after = "".join(lines[end:])

    updated_section = rewrite_section(section, args.version, args.arm_sha, args.intel_sha)
    updated = before + updated_section + after

    if updated == existing:
        return 0

    if args.check:
        print(
            f"update_readme_examples.py: error: {args.path} examples are stale",
            file=sys.stderr,
        )
        return 1

    write_text(args.path, updated)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
