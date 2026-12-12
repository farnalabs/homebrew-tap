"""Standard-library tests for the tap's workflow wiring.

These are text assertions, not a YAML parse: the tap deliberately has no
third-party dependencies, and the property under test (a trigger is declared,
a dispatch command is present, actions are on the current major) is visible in
the workflow text.

Run with ``python3 -m unittest discover -s tests -v``.
"""

from __future__ import annotations

import os
import re
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKFLOWS = os.path.join(REPO_ROOT, ".github", "workflows")


def read_workflow(name: str) -> str:
    with open(os.path.join(WORKFLOWS, name), encoding="utf-8") as handle:
        return handle.read()


class ValidateTriggerTests(unittest.TestCase):
    def test_validate_declares_workflow_dispatch(self) -> None:
        text = read_workflow("validate.yml")
        # The trigger must sit in the ``on:`` block, i.e. before the first
        # top-level ``permissions:`` key, and be a top-level trigger entry.
        on_block = text.split("permissions:", 1)[0]
        self.assertIn("workflow_dispatch:", on_block)

    def test_validate_keeps_push_and_pull_request_triggers(self) -> None:
        on_block = read_workflow("validate.yml").split("permissions:", 1)[0]
        self.assertIn("push:", on_block)
        self.assertIn("pull_request:", on_block)


class BumpDispatchTests(unittest.TestCase):
    def test_bump_dispatches_validate_for_main(self) -> None:
        text = read_workflow("bump-cask.yml")
        self.assertIn("gh workflow run validate.yml", text)
        self.assertIn('--repo "${GITHUB_REPOSITORY}"', text)
        self.assertIn("--ref main", text)

    def test_dispatch_is_gated_on_a_real_change(self) -> None:
        text = read_workflow("bump-cask.yml")
        dispatch_step = text.split("gh workflow run validate.yml", 1)[0]
        last_step = dispatch_step.rsplit("- name:", 1)[1]
        self.assertIn("if: steps.update.outputs.changed == 'true'", last_step)

    def test_bump_can_trigger_workflows(self) -> None:
        # Dispatching a workflow run needs actions: write, or the step 403s.
        on_permissions = read_workflow("bump-cask.yml").split("jobs:", 1)[0]
        self.assertIn("actions: write", on_permissions)


class BumpReadmeTests(unittest.TestCase):
    def test_bump_updates_and_commits_readme_examples(self) -> None:
        # The cask bump must also refresh the README Development examples and
        # commit them, or the examples drift on every release.
        text = read_workflow("bump-cask.yml")
        self.assertIn("update_readme_examples.py", text)
        self.assertIn("git add Casks/farna-control.rb README.md", text)


class CheckoutMajorTests(unittest.TestCase):
    def test_workflows_use_current_checkout_major(self) -> None:
        # A floor rather than an exact pin: Renovate owns further bumps, and an
        # exact assertion would fail the moment it lands one (the tap already
        # carries an open PR moving checkout to a newer major).
        for name in ("validate.yml", "bump-cask.yml"):
            with self.subTest(workflow=name):
                text = read_workflow(name)
                majors = [int(major) for major in re.findall(r"actions/checkout@v(\d+)", text)]
                self.assertTrue(majors, f"{name} pins no actions/checkout version")
                self.assertGreaterEqual(min(majors), 5, f"{name} still uses a pre-v5 actions/checkout")


if __name__ == "__main__":
    unittest.main()
