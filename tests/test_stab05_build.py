"""No network. Match the only approved CI wheel and read-only action policy."""
from pathlib import Path
import re
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
WHEEL = "ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2"


class BuildEvidence(unittest.TestCase):
    def test_verified_build_input(self):
        build = tomllib.loads((ROOT/"pyproject.toml").read_text("utf-8"))["build-system"]
        self.assertEqual(build["requires"], ["setuptools==84.2.1"])
        workflow = (ROOT/".github/workflows/python-checks.yml").read_text("utf-8")
        command = next(s for s in workflow.splitlines() if "pip install" in s)
        for flag in ("--only-binary=:all:", "--require-hashes", "--no-deps",
                     "--force-reinstall", "-r .github/build-requirements.txt"):
            self.assertIn(flag, command)
        lock = (ROOT/".github/build-requirements.txt").read_text("ascii")
        self.assertEqual(lock.splitlines(), [f"setuptools==84.2.1 --hash=sha256:{WHEEL}"])

    def test_read_only_actions(self):
        workflow = (ROOT/".github/workflows/python-checks.yml").read_text("utf-8")
        actions = re.findall(r"uses: (\S+)", workflow)
        self.assertEqual(len(actions), 2)
        for action in actions:
            self.assertRegex(action, r"^actions/(checkout|setup-python)@[a-f0-9]{40}$")
        self.assertIn("persist-credentials: false", workflow)
        self.assertIn("contents: read", workflow)
        self.assertNotIn("pull_request_target:", workflow)

    def test_ci_install_command_is_yaml_scalar(self):
        workflow = (ROOT/".github/workflows/python-checks.yml").read_text("utf8")
        install = next(line.strip() for line in workflow.splitlines() if "pip install" in line)
        value = install.removeprefix("run: ")
        if ": " in value:
            self.assertEqual(value[0], "'")
            self.assertEqual(value[-1], "'")
