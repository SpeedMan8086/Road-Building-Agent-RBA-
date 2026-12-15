"""STAB-01 independent negative oracle. Corruption is limited to disposable state."""
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from governance.ed25519 import TestIssuer, Unavailable
from governance.rehearsal import Custodian, Rehearsal, CONTEXT, Interrupted
from governance.review import encode, digest


class Journal(unittest.TestCase):
    def setUp(self):
        self.owner = Custodian(bytes(32))
        self.addCleanup(self.owner.close)
        self.lab = Rehearsal(self.owner)
        self.addCleanup(self.lab.close)

    def sql(self, command, args=()):
        with closing(sqlite3.connect(self.owner.db)) as db, db:
            db.execute(command, args)

    def test_schema_substitution(self):
        for statement in ('ALTER TABLE journal ADD COLUMN extra TEXT',
                          'CREATE TABLE extra(x)', 'DROP TABLE journal'):
            with self.subTest(statement=statement):
                raw = self.owner.db.read_bytes()
                self.sql(statement)
                self.assertEqual(self.lab.startup(), 'quarantine')
                self.assertTrue(self.owner.hold)
                self.owner.db.write_bytes(raw)

    def test_malformed_state(self):
        for row in [(1,'text',bytes(64),'published'), (1,None,bytes(64),'staging'),
                    (1,b'{}',None,'quarantine'), (1,b'{}','sig','published'),
                    (1,b'{}',bytes(63),'published'), (1,b'{}',bytes(64),'unknown'),
                    (1,b'{}',bytes(64),None), (0,b'{}',bytes(64),'staging'),
                    (1,bytes(32769),bytes(64),'published')]:
            with self.subTest(field_types=[type(x).__name__ for x in row]):
                self.sql('DELETE FROM journal')
                self.sql('INSERT INTO journal VALUES(?,?,?,?)',row)
                self.assert_denied()

    def assert_denied(self):
        before = self.owner.witness
        raw = self.owner.db.read_bytes()
        self.assertEqual(self.lab.startup(),'quarantine')
        self.assertTrue(self.owner.hold)
        self.assertFalse(self.lab.inspect('inspect_for_protection','isolated',{'isolated':('visual',())}))
        for op in [self.owner.history,self.lab.isolate,
                   lambda:self.owner.change(1,'published'),lambda:self.lab.switch(b'{}',bytes(64))]:
            with self.assertRaises(ValueError):
                op()
        self.assertEqual(self.owner.witness,before)
        self.assertEqual(self.owner.db.read_bytes(),raw)

    def test_unavailable_storage(self):
        self.owner.db.unlink()
        with self.assertRaises(ValueError):
            self.owner.history()
        self.assertTrue(self.owner.hold)
        self.assertFalse(self.owner.db.exists())

    def test_resource_caps_and_first_entry(self):
        for i in range(17):
            self.sql("INSERT INTO journal VALUES(?,?,?,'staging')",(i+1,b'{}',bytes(64)))
        with self.assertRaises(ValueError):
            self.owner.history()
        self.assertTrue(self.owner.hold)
        self.assert_denied()

    def test_no_mutation_on_schema_injection(self):
        self.sql('CREATE TRIGGER surprise AFTER INSERT ON journal BEGIN DELETE FROM journal; END')
        self.assert_denied()

    def test_wrong_chain_before_transition(self):
        try:
            signer = self.enterContext(TestIssuer())
        except Unavailable as exc:
            self.skipTest(str(exc))
        owner=Custodian(signer.public)
        self.addCleanup(owner.close)
        now=int(time.time())
        raw=encode(owner.envelope(1,'0'*64,now-1,now+60))
        row=(1,raw,signer.sign(CONTEXT+raw),'staging')
        with closing(sqlite3.connect(owner.db)) as db,db:
            db.execute('INSERT INTO journal VALUES(?,?,?,?)',row)
        owner.witness=owner.anchor([row])
        with self.assertRaises(ValueError):
            owner.change(1,'published')
        self.assertTrue(owner.hold)

    def test_revoked_publication(self):
        try:
            signer=self.enterContext(TestIssuer())
        except Unavailable as exc:
            self.skipTest(str(exc))
        owner=Custodian(signer.public)
        self.addCleanup(owner.close)
        now=int(time.time())
        raw=encode(owner.envelope(1,owner.history()[1],now-1,now+60))
        owner.change(1,'staging',raw,signer.sign(CONTEXT+raw))
        floor=owner.witness
        owner.revoked_keys.add(owner.key_id)
        with self.assertRaises(ValueError):
            owner.change(1,'published')
        self.assertTrue(owner.hold)
        self.assertEqual(owner.witness,floor)
