"""Real abrupt host exits and SQLite recovery. Synthetic bytes replace Blender I/O."""
from copy import deepcopy
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from bridge.contracts import LabError, bounded_json
from mutation import host
from mutation.contracts import parse_request, revision
from mutation.storage import write
from mutation.store import Store
from mutation.validation import validate
from tests.test_mutation import snapshot

OPERATOR = "SYNTHETIC_ENGINEER_ENG004"
STATES = dict(after_checkpoint="checkpoint_verified", after_candidate="candidate_saved",
              before_review="independently_validated")


class SyntheticIO:
    """Only the stage and inspector are doubles. Never launch Blender."""
    Store = Store
    verify_code = staticmethod(host.verify_code)
    inputs = staticmethod(host.inputs)

    @staticmethod
    def stage(root, kind, job, source, timeout):
        if kind != "mutate" or host.digest(source) != job["input_sha256"]:
            raise LabError("Unexpected simulation input")
        root.mkdir()
        write(root / "candidate.blend", {"simulation": "candidate"})
        return dict(returncode=0, pid=os.getpid(), failure=None)

    @staticmethod
    def inspect(root, source, fixture, mode, baseline):
        if fixture != "road001" or mode not in ("candidate", "recovery"):
            raise LabError("Unexpected inspection")
        candidate = mode == "candidate"
        if bounded_json(source, 1024) != {"simulation": "candidate" if candidate else "source"}:
            raise LabError("Unexpected simulation file")
        result = deepcopy(baseline)
        if candidate:
            expected = bounded_json(ROOT / "mutation/fixtures/span_expected.json", 65536)
            for v, p in zip(result["objects"][0]["mesh"]["vertices"],
                            expected["expected_vertices"], strict=True):
                v["co"] = p
        return validate(baseline, result, changed=candidate), result


def interrupted(root, fault):
    store = Store(root / "authority")
    request = parse_request(store.issue("road001", OPERATOR))
    host._execute(root, request, engineering_fault=fault, _adapter=SyntheticIO)
    raise AssertionError("Expected injected process exit")


class Restart(unittest.TestCase):
    def start(self, fault):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (root / "transactions").mkdir()
        (root / "sources").mkdir()
        source = root / "sources/road001.blend"
        snap = root / "sources/road001.json"
        write(source, {"simulation": "source"})
        write(snap, snapshot())
        store = Store.create(root / "authority")
        self.record = dict(sha256=host.digest(source), revision=revision(snapshot()),
                           snapshot_sha256=host.digest(snap))
        store.register("road001", self.record)
        other = parse_request(store.issue("road001", OPERATOR))
        proc = subprocess.run([sys.executable, "-I", "-B", "-S", str(Path(__file__).resolve()), fault],
                              cwd=root, stdin=subprocess.DEVNULL, timeout=30)
        self.assertEqual(proc.returncode, 86)
        tx, = Store(root / "authority").unfinished()
        self.assertEqual(tx["state"], STATES[fault])
        self.assertNotEqual(tx["pid"], os.getpid())
        with self.assertRaises(LabError):
            store.claim(other)
        return root, tx, other

    def test_host_exit_and_reread(self):
        for fault in STATES:
            with self.subTest(fault=fault):
                root, tx, other = self.start(fault)
                result, = host.recover(root, _adapter=SyntheticIO)
                self.assertEqual(result["state"], "recovery_verified")
                evidence = result["evidence"]
                self.assertEqual(evidence["recovered_sha256"], self.record["sha256"])
                self.assertEqual(evidence["recovered_revision"], self.record["revision"])
                self.assertEqual(evidence["quarantined_candidate_sha256"], evidence.get("candidate_sha256"))
                self.assertEqual(host.recover(root, _adapter=SyntheticIO), [])
                reopened = Store(root / "authority")
                with self.assertRaises(LabError):
                    reopened.claim(parse_request(tx["request"]))
                self.assertNotEqual(reopened.claim(other), tx["id"])

    def test_failed_recovery_blocks_same_fixture_across_restart(self):
        for prior in (True, False):
            with self.subTest(prior=prior):
                self.check_block(prior)

    def check_block(self, prior):
        root, tx, other = self.start("after_candidate")
        folder = root / "transactions" / tx["id"]
        # Preserve the original synthetic checkpoint as evidence of the mismatch.
        (folder / "checkpoint.blend").rename(folder / "retained.blend")
        write(folder / "checkpoint.blend", {"simulation": "wrong"})
        result, = host.recover(root, _adapter=SyntheticIO)
        self.assertEqual(result["state"], "blocked")
        self.assertIn("checkpoint mismatch", result["evidence"]["recovery_failure"])
        self.assertFalse(list(folder.glob("recovery-*")))
        store = Store(root / "authority")
        request = other if prior else parse_request(store.issue("road001", OPERATOR))
        with self.assertRaisesRegex(LabError, "blocked"):
            Store(root / "authority").claim(request)
        approval = store.read("approval", request.approval_id)
        self.assertEqual(approval["state"], "issued")
        self.assertIsNone(approval["transaction"])
        self.assertEqual(store.read("transaction", tx["id"]), result)
        self.assertEqual(store.unfinished(), [])
        store.register("guard001", dict(self.record, sha256="a"*64))
        self.assertTrue(store.claim(parse_request(store.issue("guard001", OPERATOR))))


if __name__ == "__main__" and sys.argv[1:] and sys.argv[1] in STATES:
    interrupted(Path.cwd(), sys.argv[1])
