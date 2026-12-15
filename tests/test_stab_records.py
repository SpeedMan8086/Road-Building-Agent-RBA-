"""STAB-03 disposable synthetic authority only. No Blender calls."""
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from mutation.contracts import LabError, parse_request
from mutation.store import Store


class RecordIntegrity(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())) / 'authority'
        self.store = Store.create(root)
        self.store.register('road001', {'sha256': 'a'*64, 'revision': 'b'*64})
        self.request = parse_request(self.store.issue('road001', 'SYNTHETIC_ENGINEER_ENG004'))
        self.path = root / 'journal.sqlite'

    def test_partial_rollback(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            old = db.execute("SELECT * FROM records WHERE kind='approval'").fetchone()
        self.store.revoke(self.request.approval_id)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT OR REPLACE INTO records VALUES(?,?,?,?)", old)
        with self.assertRaises(LabError):
            self.store.claim(self.request)

    def test_deleted_transaction(self):
        self.store.claim(self.request)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DELETE FROM records WHERE kind='transaction'")
        with self.assertRaises(LabError):
            self.store.unfinished()

    def test_missing_database(self):
        self.path.unlink()
        with self.assertRaises(LabError):
            self.store.unfinished()
        self.assertFalse(self.path.exists())
