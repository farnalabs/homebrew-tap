#!/usr/bin/env python3
"""Render the farna-control Homebrew cask from a release version and DMG hashes.

Stdlib only. Provides:

    render_cask(version, arm_sha, intel_sha) -> str
    parse_sha256sums(text) -> dict[str, str]
    version_tuple(v) -> tuple[int, ...]

and a CLI with --output, --check and --current modes. Invalid input fails
loudly: a clear message on stderr and exit code 2.
"""

from __future__ import annotations

import argparse
import difflib
import os
import re
import sys

VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
# Matches "<64 hex>  <filename>" or "<64 hex> *<filename>" (binary marker).
CHECKSUM_LINE_RE = re.compile(r"^([0-9a-fA-F]{64})\s+[* ]?(\S.*?)\s*$")

CASK_TEMPLATE = """\
cask "farna-control" do
  version "@@VERSION@@"

  on_arm do
    sha256 "@@ARM_SHA@@"

    url "https://github.com/farnalabs/farna-control/releases/download/bundle-v#{version}/FarnaControl-#{version}-macos-arm64.dmg",
        verified: "github.com/farnalabs/farna-control/"
  end
  on_intel do
    sha256 "@@INTEL_SHA@@"

    url "https://github.com/farnalabs/farna-control/releases/download/bundle-v#{version}/FarnaControl-#{version}-macos-x86_64.dmg",
        verified: "github.com/farnalabs/farna-control/"
  end

  name "Farna Control"
  desc "Agent governance platform for agentic SDLC pipelines"
  homepage "https://farna.dev/"

  livecheck do
    url "https://github.com/farnalabs/farna-control/releases"
    regex(/bundle-v?(\\d+(?:\\.\\d+)+)/i)
    strategy :page_match
  end

  depends_on :macos

  app "Farna Control.app"

  uninstall launchctl: "dev.farna.control.launcher",
            quit:      "dev.farna.control"

  zap trash: "~/Library/Application Support/Farna Control"
end
"""

DEFAULT_CASK_PATH = os.path.join("Casks", "farna-control.rb")


def render_cask(version: str, arm_sha: str, intel_sha: str) -> str:
    """Return the exact cask text for the given version and DMG hashes."""
    validate_version(version)
    validate_sha(arm_sha, "arm")
    validate_sha(intel_sha, "intel")
    return (
        CASK_TEMPLATE.replace("@@VERSION@@", version)
        .replace("@@ARM_SHA@@", arm_sha)
        .replace("@@INTEL_SHA@@", intel_sha)
    )


def parse_sha256sums(text: str) -> dict[str, str]:
    """Parse a SHA256SUMS file into {filename: digest}."""
    result: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        match = CHECKSUM_LINE_RE.match(line)
        if not match:
            continue
        digest, filename = match.group(1), match.group(2)
        result[filename] = digest.lower()
    return result


def version_tuple(version: str) -> tuple[int, ...]:
    """Return the numeric components of a dotted version string as a tuple."""
    if not VERSION_RE.match(version):
        raise ValueError(f"invalid version {version!r}: expected MAJOR.MINOR.PATCH")
    return tuple(int(part) for part in version.split("."))


def validate_version(version: str) -> None:
    if not isinstance(version, str) or not VERSION_RE.match(version):
        fail(f"invalid version {version!r}: expected MAJOR.MINOR.PATCH (e.g. 0.4.8)")


def validate_sha(sha: str, label: str) -> None:
    if not isinstance(sha, str) or not SHA_RE.match(sha):
        fail(
            f"invalid {label} sha256 {sha!r}: expected 64 lowercase hex characters"
        )


def fail(message: str) -> "None":
    print(f"render_cask.py: error: {message}", file=sys.stderr)
    raise SystemExit(2)


def read_text(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")


def write_text(path: str, text: str) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    try:
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
    except OSError as exc:
        fail(f"cannot write {path}: {exc}")


def current_version(cask_path: str) -> str:
    text = read_text(cask_path)
    match = re.search(r'^\s*version\s+"([^"]+)"', text, re.MULTILINE)
    if not match:
        fail(f"no version line found in {cask_path}")
    return match.group(1)


def check(cask_path: str, rendered: str) -> int:
    existing = read_text(cask_path)
    if existing == rendered:
        return 0
    existing_lines = existing.splitlines(keepends=True)
    rendered_lines = rendered.splitlines(keepends=True)
    diff = difflib.unified_diff(
        existing_lines,
        rendered_lines,
        fromfile=f"{cask_path} (committed)",
        tofile=f"{cask_path} (rendered)",
    )
    summary = "".join(diff)
    print(
        f"render_cask.py: error: {cask_path} does not match the rendered cask",
        file=sys.stderr,
    )
    sys.stderr.write(summary)
    if not summary.endswith("\n"):
        sys.stderr.write("\n")
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Render the farna-control Homebrew cask.")
    parser.add_argument("--version", help="release version, e.g. 0.4.8")
    parser.add_argument("--arm-sha", help="sha256 of the macos-arm64 DMG")
    parser.add_argument("--intel-sha", help="sha256 of the macos-x86_64 DMG")
    parser.add_argument("--output", help="write the rendered cask to this path")
    parser.add_argument(
        "--check",
        action="store_true",
        help="compare the rendered cask against the committed cask (exit 1 on mismatch)",
    )
    parser.add_argument(
        "--current",
        action="store_true",
        help="print the version currently pinned in the cask",
    )
    parser.add_argument(
        "--cask",
        default=DEFAULT_CASK_PATH,
        help=f"cask path for --check/--current (default: {DEFAULT_CASK_PATH})",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.current:
        print(current_version(args.cask))
        return 0

    missing = [
        name
        for name, value in (
            ("--version", args.version),
            ("--arm-sha", args.arm_sha),
            ("--intel-sha", args.intel_sha),
        )
        if value is None
    ]
    if missing:
        fail("missing required argument(s): " + ", ".join(missing))

    rendered = render_cask(args.version, args.arm_sha, args.intel_sha)

    if args.check:
        return check(args.cask, rendered)

    if args.output:
        write_text(args.output, rendered)
        return 0

    sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
