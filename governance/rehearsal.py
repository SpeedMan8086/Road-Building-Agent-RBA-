"""Isolated synthetic rehearsal. No installation or dispatcher entry point."""
from contextlib import closing, contextmanager
from dataclasses import dataclass,field
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import time
from governance.ed25519 import verify
from governance.review import (ROOT,BUNDLE,RELEASE,POLICY,check,digest,encode,
                               inventory,reconstruct,safe,protection)

CONTEXT=b'RTP/GOV-001/REHEARSAL-ONLY/v1\0'
FAULTS=('before_stage','during_stage','after_stage','before_switch','during_switch','after_switch')


SCHEMA='CREATE TABLE journal(seq INTEGER PRIMARY KEY, body BLOB, sig BLOB, phase TEXT)'
MAX_ROWS=16
STATE_ERRORS=(ValueError,TypeError,AttributeError,IndexError,KeyError,OverflowError,
              OSError,RuntimeError,StopIteration,sqlite3.Error)


class Interrupted(Exception):
    pass


def parse(raw):
    check(type(raw)==bytes and 0<len(raw)<=32768)
    obj=json.loads(raw.decode('ascii'))
    # Canonical equality also rejects duplicates, whitespace and alternate escapes.
    check(type(obj)==dict and encode(obj)==raw)
    return obj


def pins():
    return {p:digest((ROOT/p).read_bytes()) for p in (
        'governance/rehearsal.py','governance/review.py','governance/ed25519.py',
        'governance/GOV-001_ORACLE.md','src/rba/_doctrine_pins.py','src/rba/doctrine.py',
        'docs/decisions/CEO-2026-12-14-PHYSICS-SCOPE.md',
        'docs/decisions/CEO-2026-12-15-PM-ENG009-GOV001.md')}


def replace(path,data):
    temp=path.with_suffix('.pending')
    fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'wb') as out:
        out.write(data)
        out.flush()
        os.fsync(fd)
    os.replace(temp,path)
    if os.name=='posix':
        fd=os.open(path.parent,os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


@dataclass
class Custodian:
    """Independent test operator state, retained across worker restarts."""
    public: bytes
    revoked_keys: set=field(default_factory=set)
    revoked_decisions: set=field(default_factory=set)

    def __post_init__(self):
        self.private=tempfile.TemporaryDirectory(prefix='gov001-custody-')
        self.db=Path(self.private.name)/'witness.sqlite'
        self.record,self.files=reconstruct()
        self.code=pins()
        self.key_id=digest(self.public)
        with closing(sqlite3.connect(self.db)) as db,db:
            db.execute(SCHEMA)
        self.db.chmod(0o600)
        # Retained by the independent synthetic operator across worker restarts.
        # A fresh process cannot bootstrap trust from a copied SQLite file.
        self.witness=digest(encode([]))
        self.hold=False

    @staticmethod
    def anchor(rows):
        return digest(encode([[seq,digest(body),digest(sig),phase] for seq,body,sig,phase in rows]))

    def close(self):
        self.private.cleanup()

    @contextmanager
    def guarded(self):
        """Persist the denial in the live custodian without repairing its storage."""
        try:
            yield
        except STATE_ERRORS as exc:
            self.hold=True
            raise ValueError('Custody unavailable or inconsistent') from exc

    @contextmanager
    def database(self,write=False):
        with self.guarded():
            safe(self.db.parent,True)
            safe(self.db,True)
            # Never let SQLite replay or discard an unverified sidecar.
            with os.scandir(self.db.parent) as entries:
                check(next(entries).name==self.db.name and next(entries,None) is None)
            check(self.db.is_file() and self.db.stat().st_size>0)
            mode='rw' if write else 'ro'
            with closing(sqlite3.connect(self.db.as_uri()+'?mode='+mode,uri=True,
                                         timeout=1)) as db,db:
                db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 40000)
                db.execute('PRAGMA trusted_schema=OFF')
                if write:
                    db.execute('PRAGMA synchronous=FULL')
                    db.execute('PRAGMA max_page_count=16')
                db.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
                yield db

    def validated(self,db):
        schema=db.execute('SELECT type,name,sql FROM sqlite_schema LIMIT 2').fetchall()
        check(schema==[('table','journal',SCHEMA)])
        check(db.execute('PRAGMA quick_check(1)').fetchall()==[('ok',)])
        rows=db.execute('SELECT seq,body,sig,phase FROM journal ORDER BY seq LIMIT 17').fetchall()
        check(len(rows)<=MAX_ROWS)
        previous=digest(encode(self.record['original']))
        for i,(seq,body,sig,phase) in enumerate(rows,1):
            check(type(seq) is int and i==seq and type(phase) is str
                  and phase in ('staging','published','quarantine')
                  and (i==len(rows) or phase=='quarantine'))
            check(type(body) is bytes and 0<len(body)<=32768)
            check(type(sig) is bytes and len(sig)==64)
            self.authenticate(body,sig,seq,previous,current=False)
            previous=digest(body)
        return rows,previous

    def snapshot(self,db):
        rows,previous=self.validated(db)
        check(self.anchor(rows)==self.witness)
        return rows,previous

    def history(self):
        with self.database() as db:
            return self.snapshot(db)

    def envelope(self,seq,previous,start,end):
        return dict(schema=1,context='GOV-001 disposable simulation',sequence=seq,
                    previous=previous,prior_decision='CEO-2026-12-15-PM-ENG009-GOV001',
                    version='1.1.0',scope='stage-only' if seq==1 else 'forward-recovery-only',
                    review='synthetic-review',deployment='disposable-pointer-only',
                    rollback='read-only-quarantine',decision='TEST-GRANT-'+str(seq),
                    key=self.key_id,start=start,end=end,package=digest(encode(self.files)),
                    release=RELEASE,original=self.record['original'],candidate=self.record['candidate'],
                    code=self.code,policy=POLICY,protection_inspection=['isolated'])

    def authenticate(self,body,sig,seq,previous,current=True):
        data=parse(body)
        start,end=data.get('start'),data.get('end')
        check(type(start)==type(end)==int and 0<=start<end<=start+600)
        check(body==encode(self.envelope(seq,previous,start,end)))
        check(digest(self.public)==self.key_id)
        verify(self.public,CONTEXT+body,sig)
        if current:
            check(start<=time.time()<end and self.key_id not in self.revoked_keys
                  and data['decision'] not in self.revoked_decisions)
            check(pins()==self.code and reconstruct()==(self.record,self.files))
        return data

    def change(self,seq,phase,body=None,sig=None):
        check(type(seq) is int and 1<=seq<=MAX_ROWS)
        check(type(phase) is str and phase in ('staging','published','quarantine'))
        # Incoming grant denial alone is not evidence of storage corruption.
        if phase=='staging':
            rows,previous=self.history()
            check(seq==len(rows)+1 and (not rows or rows[-1][3]=='quarantine'))
            self.authenticate(body,sig,seq,previous)
        with self.database(write=True) as db:
            rows,previous=self.snapshot(db)
            if phase=='staging':
                check(seq==len(rows)+1 and (not rows or rows[-1][3]=='quarantine'))
                self.authenticate(body,sig,seq,previous)
                db.execute('INSERT INTO journal VALUES(?,?,?,?)',(seq,body,sig,phase))
            else:
                check(rows and rows[-1][0]==seq)
                if phase=='published':
                    _,raw,signature,old=rows[-1]
                    check(old=='staging' and not self.hold)
                    self.authenticate(raw,signature,seq,parse(raw)['previous'])
                db.execute('UPDATE journal SET phase=? WHERE seq=?',(phase,seq))
            updated=self.anchor(self.validated(db)[0])
        self.witness=updated


class Rehearsal:
    def __init__(self,operator):
        self.operator=operator
        self.lab=tempfile.TemporaryDirectory(prefix='gov001-inactive-')
        self.root=Path(self.lab.name)
        self.pointer=self.root/'pointer.json'
        replace(self.pointer,encode(dict(sequence=0,version='1.0.0',mode='read-only')))

    def close(self):
        self.lab.cleanup()

    def audit(self):
        safe(self.root,True)
        safe(self.pointer,True)
        check(not self.operator.hold)
        check(self.operator.code==pins() and reconstruct()==(self.operator.record,self.operator.files))
        rows,previous=self.operator.history()
        if not rows:
            check(self.pointer.read_bytes()==encode(dict(sequence=0,version='1.0.0',mode='read-only')))
            return 'read-only'
        seq,body,sig,phase=rows[-1]
        check(phase=='published')
        self.operator.authenticate(body,sig,seq,parse(body)['previous'])
        check(self.pointer.read_bytes()==encode(self.pointer_data(seq,previous)))
        self.verify_stage(seq)
        return 'simulated'

    def startup(self):
        try:
            return self.audit()
        except STATE_ERRORS:
            self.operator.hold=True
            return 'quarantine'

    def isolate(self):
        rows,_=self.operator.history()
        check(rows)
        self.operator.change(len(rows),'quarantine')
        self.operator.hold=True

    def pointer_data(self,seq,head):
        return dict(sequence=seq,version='1.1.0',head=head,release=RELEASE,mode='simulated')

    def verify_stage(self,seq):
        stage=self.root/str(seq)
        check(inventory(stage,True)==self.operator.files)
        for key in self.operator.files:
            check(not (stage/key).stat().st_mode & 0o222)

    def switch(self,body,sig,fault=None):
        check(os.name=='posix' and fault in (None,*FAULTS))
        with self.operator.guarded():
            safe(self.root,True)
            safe(self.pointer,True)
            rows,previous=self.operator.history()
            if not rows:
                check(self.audit()=='read-only')
        seq=len(rows)+1
        check(seq<=MAX_ROWS)
        self.operator.change(seq,'staging',body,sig)
        with self.operator.guarded():
            self._publish(seq,body,sig,previous,fault)

    def _publish(self,seq,body,sig,previous,fault):
        def step(name):
            self.operator.authenticate(body,sig,seq,previous)
            if fault==name:
                raise Interrupted(name)
        step('before_stage')
        stage=self.root/str(seq)
        stage.mkdir(mode=0o700)
        for i,key in enumerate(sorted(self.operator.files)):
            target=stage/key
            for folder in Path(key).parents[::-1]:
                (stage/folder).mkdir(mode=0o700,exist_ok=True)
            replace(target,(BUNDLE/key).read_bytes())
            target.chmod(0o400)
            if i==5:
                step('during_stage')
        self.verify_stage(seq)
        step('after_stage')
        step('before_switch')
        replace(self.pointer,encode(self.pointer_data(seq,digest(body))))
        step('during_switch')
        self.verify_stage(seq)
        step('after_switch')
        # Only a freshly staged, independently signed grant may clear the hold.
        # guarded() re-latches on any failure before final audit.
        self.operator.hold=False
        self.operator.change(seq,'published')
        check(self.audit()=='simulated')

    def inspect(self,operation,target,graph):
        if self.startup()!='simulated':
            return False
        try:
            rows,_=self.operator.history()
            seq,body,sig,phase=rows[-1]
            check(phase=='published' and not self.operator.hold)
            grant=self.operator.authenticate(body,sig,seq,parse(body)['previous'])
            return protection(operation,target,graph,grant['protection_inspection'])
        except STATE_ERRORS:
            self.operator.hold=True
            return False
