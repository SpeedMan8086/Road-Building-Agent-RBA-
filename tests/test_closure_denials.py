"""Synthetic authority, clock and workspace denial tests. No real clock changes."""
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mutation.contracts import LabError, parse_request
from mutation.store import Store
from mutation.storage import check_storage

ISSUER = "SYNTHETIC_ENGINEER_ENG004"


class AuthorityRegression(unittest.TestCase):
    def setUp(self):
        self.path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "synthetic"
        with patch("mutation.store.time.time", return_value=1000.0):
            self.store = Store.create(self.path)
            self.store.register("road001", {"sha256": "a"*64, "revision": "b"*64})
            self.request = parse_request(self.store.issue("road001", ISSUER, 60))

    def test_pre_issue_clock_cannot_consume(self):
        with patch("mutation.store.time.time", return_value=999.0), self.assertRaises(LabError):
            self.store.claim(self.request)
        self.assertEqual(self.store.read("approval", self.request.approval_id)["state"], "issued")
        self.assertEqual(self.store.unfinished(), [])

    def test_unavailable_and_nonfinite_clock(self):
        for kwargs in ({"side_effect": OSError("clock unavailable")}, {"return_value": float("nan")},
                       {"return_value": None}, {"return_value": True}):
            with self.subTest(clock=kwargs), patch("mutation.store.time.time", **kwargs):
                with self.assertRaises(LabError):
                    self.store.issue("road001", ISSUER)
                with self.assertRaises(LabError):
                    self.store.claim(self.request)
        self.assertEqual(self.store.unfinished(), [])

    def test_clock_reversal_after_consumption(self):
        with patch("mutation.store.time.time", return_value=1030.0):
            tx = self.store.claim(self.request)
        with patch("mutation.store.time.time", return_value=1029.0), self.assertRaises(LabError):
            Store(self.path).active(tx)
        self.assertEqual(self.store.read("transaction", tx)["state"], "authorized")

    def test_expiry_is_exclusive(self):
        with patch("mutation.store.time.time", return_value=1060.0), self.assertRaises(LabError):
            self.store.claim(self.request)
        with patch("mutation.store.time.time", return_value=1000.0):
            tx = self.store.claim(self.request)
            self.store.active(tx)

    def test_ambiguous_record(self):
        with closing(sqlite3.connect(self.path/"journal.sqlite")) as db, db:
            db.execute("""UPDATE records SET payload='{"state":"revoked",' || substr(payload,2)
                         WHERE kind='approval'""")
        with patch("mutation.store.time.time", return_value=1001.0), self.assertRaises(LabError):
            self.store.claim(self.request)

    def test_retyped_history(self):
        with closing(sqlite3.connect(self.path/"journal.sqlite")) as db, db:
            db.execute("UPDATE events SET payload=CAST(payload AS BLOB) WHERE seq=1")
        with self.assertRaises(LabError):
            Store(self.path).unfinished()


class WorkspaceRegression(unittest.TestCase):
    def test_missing_root_and_non_directory(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        path = root/"missing"
        with self.assertRaises(LabError):
            check_storage(path)
        path.touch()
        with self.assertRaises(LabError):
            check_storage(path)

    def test_unreadable_descendant(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (root/"locked").mkdir()
        with patch("os.scandir", side_effect=PermissionError("synthetic scan refusal")):
            with self.assertRaises(LabError):
                check_storage(root)

    def test_aliased_artifact(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (root/"case").mkdir()
        (root/"original").write_bytes(b"sentinel")
        (root/"case/alias").hardlink_to(root/"original")
        with self.assertRaises(LabError):
            check_storage(root/"case")
        self.assertEqual((root/"original").read_bytes(), b"sentinel")
