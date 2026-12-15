"""Rehearse only with a disposable, explicitly synthetic OpenSSL issuer."""
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys
import time
import unittest
import multiprocessing
import ssl
from governance.rehearsal import pins

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from governance.ed25519 import TestIssuer, Unavailable
from governance.rehearsal import CONTEXT, Custodian, FAULTS, Interrupted, Rehearsal
from governance.review import BUNDLE, POLICY, digest, encode, protection, reconstruct


def fresh_worker(state,root,pipe):
    # A new interpreter gets only the host's verification context.
    operator=Custodian.__new__(Custodian)
    vars(operator).update(state)
    lab=Rehearsal.__new__(Rehearsal)
    lab.operator=operator
    lab.root=root
    lab.pointer=root/'pointer.json'
    pipe.send((os.getpid(),lab.startup()))
    pipe.close()


class Integrity(unittest.TestCase):
    def test_reconstruct(self):
        record,files=reconstruct()
        self.assertEqual(len(record['candidate']),13)
        self.assertEqual(len(files),29)
        print('GOV_CODE',json.dumps(pins(),sort_keys=True),flush=True)
        print('GOV_BUNDLE',digest(encode(files)),flush=True)

    def test_dependency_exclusion(self):
        graph={'isolated':('visual',()),'guard':('physics',('mesh',)),
               'alias':('visual',('mesh',)),'mesh':('visual',()),
               'parent':('visual',('alias',)),'unknown':('unknown',())}
        before=encode(graph)
        for op in ('create','duplicate','rename','delete','subdivide','smooth','move',
                   'material','modifier','parent','collection','optimize','export_collision'):
            for target in graph:
                self.assertFalse(protection(op,target,graph,set(graph)))
        for target in graph:
            self.assertEqual(protection('inspect_for_protection',target,graph,set(graph)),target=='isolated')
        self.assertFalse(protection('inspect_for_protection','isolated',graph,set()))
        self.assertEqual(encode(graph),before)


@unittest.skipUnless(sys.platform.startswith('linux'),'Linux CPython OpenSSL 3 synthetic rehearsal')
class Migration(unittest.TestCase):
    def setUp(self):
        try:
            self.signer=self.enterContext(TestIssuer())
        except Unavailable as exc:
            self.skipTest(str(exc))
        self.owner=Custodian(self.signer.public)
        self.addCleanup(self.owner.close)
        self.lab=Rehearsal(self.owner)
        self.addCleanup(self.lab.close)
        self.assertEqual(self.lab.startup(),'read-only')

    def grant(self,**changes):
        rows,head=self.owner.history()
        now=int(time.time())
        grant=self.owner.envelope(len(rows)+1,head,now-1,now+300)
        grant.update(changes)
        body=encode(grant)
        return body,self.signer.sign(CONTEXT+body)

    def test_envelope(self):
        body,sig=self.grant()
        with TestIssuer() as other:
            for bad in (None,b'',sig[:-1],bytes(64),other.sign(CONTEXT+body)):
                with self.assertRaises(ValueError):
                    self.lab.switch(body,bad)
        for raw in ((BUNDLE/'release.json').read_bytes(),body+b' ',b'{"a":1,"a":1}',b'\xff',b'x'*32769):
            with self.assertRaises(ValueError):
                self.lab.switch(raw,sig)
        for field in ('key','candidate','review','rollback','deployment','previous','scope',
                      'code','release','policy','sequence','decision','prior_decision','version','extra'):
            with self.assertRaises(ValueError):
                self.lab.switch(*self.grant(**{field:'untrusted'}))
        with self.assertRaises(ValueError):
            self.lab.switch(*self.grant(start=1,end=100))
        with self.assertRaises(ValueError):
            self.lab.switch(*self.grant(start=int(time.time())+100))
        self.owner.revoked_keys.add(self.owner.key_id)
        with self.assertRaises(ValueError):
            self.lab.switch(body,sig)
        self.assertEqual(self.lab.startup(),'read-only')

    def test_authenticated_switch(self):
        pair=self.grant()
        self.lab.switch(*pair)
        self.assertEqual(self.lab.startup(),'simulated')
        graph={'isolated':('visual',())}
        self.assertTrue(self.lab.inspect('inspect_for_protection','isolated',graph))
        self.assertFalse(self.lab.inspect('duplicate','isolated',graph))
        graph['guard']=('physics',('isolated',))
        self.assertFalse(self.lab.inspect('inspect_for_protection','isolated',graph))
        self.owner.revoked_decisions.add('TEST-GRANT-1')
        self.assertEqual(self.lab.startup(),'quarantine')
        self.lab.isolate()
        with self.assertRaises(ValueError):
            self.lab.switch(*pair)
        self.lab.switch(*self.grant())
        self.assertEqual(self.lab.startup(),'simulated')
        print('GOV_CRYPTO',ssl.OPENSSL_VERSION,flush=True)
        print('GOV_SWITCH',os.getpid(),digest(pair[0]),digest(self.lab.pointer.read_bytes()),flush=True)

    def restart(self,expected):
        ctx=multiprocessing.get_context('spawn')
        reader,writer=ctx.Pipe(duplex=False)
        state={k:vars(self.owner)[k] for k in ('public','revoked_keys','revoked_decisions',
                                               'db','record','files','code','key_id','witness')}
        # Re-evaluate durable state independently, without inheriting a prior latch.
        state['hold']=False
        child=ctx.Process(target=fresh_worker,args=(state,self.lab.root,writer))
        child.start()
        writer.close()
        child.join(20)
        if child.is_alive():
            child.kill()
            child.join()
        self.assertEqual(child.exitcode,0)
        pid,result=reader.recv()
        reader.close()
        self.assertEqual(result,expected)
        return pid

    def test_interruptions(self):
        for seq,fault in enumerate(FAULTS,1):
            pair=self.grant()
            with self.assertRaises(Interrupted):
                self.lab.switch(*pair,fault=fault)
            pid=self.restart('quarantine')
            print('GOV_RESTART',fault,pid,'quarantine',flush=True)
            self.assertEqual(self.lab.startup(),'quarantine')
            self.lab.isolate()
            with self.assertRaises(ValueError):
                self.lab.switch(*pair)
            self.assertEqual(len(self.owner.history()[0]),seq)
            print('GOV_FAULT',fault,seq,digest(pair[0]),self.lab.startup(),self.owner.witness,digest(self.lab.pointer.read_bytes()),flush=True)
        self.lab.switch(*self.grant())
        self.assertEqual(len(self.owner.history()[0]),7)
        print('GOV_RECOVERED',self.restart('simulated'),self.owner.witness,
              digest(self.lab.pointer.read_bytes()),flush=True)
        self.assertEqual(self.lab.startup(),'simulated')

    def test_state_and_journal(self):
        original=self.lab.pointer.read_bytes()
        self.lab.switch(*self.grant())
        self.lab.pointer.write_bytes(original)
        self.assertEqual(self.lab.startup(),'quarantine')
        self.lab.isolate()
        self.lab.switch(*self.grant())
        with sqlite3.connect(self.owner.db) as db:
            db.execute('UPDATE journal SET sig=zeroblob(64) WHERE seq=1')
        db.close()
        self.assertEqual(self.lab.startup(),'quarantine')

    def test_floor_substitution(self):
        self.lab.switch(*self.grant())
        self.lab.isolate()
        self.lab.switch(*self.grant())
        with sqlite3.connect(self.owner.db) as db:
            db.execute('DELETE FROM journal WHERE seq=2')
        db.close()
        self.assertEqual(self.lab.startup(),'quarantine')
        with self.assertRaises(ValueError):
            self.owner.history()

    def test_staged_bytes(self):
        self.lab.switch(*self.grant())
        folder=self.lab.root/'1'
        target=folder/'candidate/NORTH_STAR.md.txt'
        old=target.read_bytes()
        target.chmod(0o600)
        with self.assertRaises(ValueError):
            self.lab.verify_stage(1)
        target.write_bytes((folder/'archive/NORTH_STAR.md.txt').read_bytes())
        # Exercise each verification independently even after quarantine latches.
        target.chmod(0o400)
        with self.assertRaises(ValueError):
            self.lab.verify_stage(1)
        target.unlink()
        with self.assertRaises(ValueError):
            self.lab.verify_stage(1)
        target.symlink_to(BUNDLE/'candidate/NORTH_STAR.md.txt')
        with self.assertRaises(ValueError):
            self.lab.verify_stage(1)
        target.unlink()
        target.write_bytes(old)
        target.chmod(0o400)
        (folder/'extra').write_bytes(b'untrusted')
        self.assertEqual(self.lab.startup(),'quarantine')
