"""Trusted synthetic operator store: atomic consumption, signed records and history.

Same-user host/key custody is a stated lab trust assumption, not CEO authentication.
"""
from contextlib import contextmanager, closing
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import sqlite3
import time
import uuid

from bridge.contracts import LabError, regular_file, reject_links
from mutation.contracts import MutationRequest, LIMITS, canonical, identifier, parse_request

TRANSITIONS = {
    'authorized': {'checkpoint_verified', 'failed'},
    'checkpoint_verified': {'executing', 'failed'},
    'executing': {'candidate_saved', 'failed'},
    'candidate_saved': {'independently_validated', 'failed'},
    'independently_validated': {'awaiting_review', 'failed'},
    'awaiting_review': {'failed'},
    'failed': {'recovery_verified', 'blocked'},
    'recovery_verified': set(), 'blocked': set(),
}


@contextmanager
def exclusive_lock(root):
    """Nonblocking OS advisory lock; abandoned locks release on process death."""
    p = reject_links(Path(root)/'execution.lock')
    if p.exists():
        regular_file(p, 1)
    with p.open('a+b') as f:
        if f.tell() == 0:
            f.write(b'0'); f.flush()
        f.seek(0)
        try:
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise LabError('Concurrent execution/recovery denied') from exc
        try:
            yield
        finally:
            f.seek(0)
            if os.name == 'nt':
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(f, fcntl.LOCK_UN)


class Store:
    request_type = MutationRequest
    fixture_ids = ("road001", "guard001")
    def __init__(self, root):
        self.root = reject_links(Path(root))
        key_path=regular_file(self.root/'synthetic.key', 32)
        if os.name=='posix' and (key_path.stat().st_mode & 0o077 or self.root.stat().st_mode & 0o077):
            raise LabError('Authority directory/key must be private to host user')
        self.key = key_path.read_bytes()
        if len(self.key) != 32:
            raise LabError('Invalid synthetic key')
        regular_file(self.root/'journal.sqlite', 16*1024*1024)

    @classmethod
    def create(cls, root):
        root = reject_links(Path(root))
        root.mkdir(mode=0o700)
        with (root/'synthetic.key').open('xb') as f:
            f.write(secrets.token_bytes(32))
        (root/'synthetic.key').chmod(0o600)
        with closing(sqlite3.connect(root/'journal.sqlite')) as db, db:
            db.executescript('CREATE TABLE records(kind TEXT,id TEXT,payload TEXT,mac TEXT,PRIMARY KEY(kind,id));'
                             'CREATE TABLE events(seq INTEGER PRIMARY KEY,payload TEXT,mac TEXT);')
        (root/'journal.sqlite').chmod(0o600)
        from mutation.storage import sync_dir
        sync_dir(root)
        store = cls(root)
        with closing(sqlite3.connect(root/'journal.sqlite')) as db, db:
            store.put(db, 'meta', 'head', store.head(db, 0, '0'*64))
        return store

    def sign(self, data):
        return hmac.new(self.key, canonical(data), hashlib.sha256).hexdigest()

    def head(self, db, count, previous):
        # Bind the entire current record set, including each identity and MAC.
        # An older valid approval must not compose with a newer event history.
        rows = db.execute("SELECT kind,id,mac FROM records "
                          "WHERE NOT (kind='meta' AND id='head') ORDER BY kind,id")
        return {'count': count, 'mac': previous, 'records_v2': self.sign(list(rows))}

    def capacity(self, db):
        for table, limit in (('records', 256), ('events', 2048)):
            if db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0] > limit:
                raise LabError('Journal capacity reached; archive through trusted engineering review')

    @staticmethod
    def decode(payload):
        # Authenticate only the exact representation written by put/event.
        if type(payload) is not str:
            raise LabError('Invalid journal storage class')
        value = json.loads(payload)
        if type(value) is not dict or canonical(value).decode() != payload:
            raise LabError('Noncanonical journal payload')
        return value

    @staticmethod
    def timestamp(value):
        if type(value) not in (int, float) or not 0 <= value < 2**53:
            raise LabError('Invalid synthetic clock')
        return value

    def clock(self, db):
        # Local consistency only. A complete store rollback needs an independent witness.
        try:
            now = self.timestamp(time.time())
        except (OSError, OverflowError) as exc:
            raise LabError('Synthetic clock unavailable') from exc
        row = db.execute('SELECT payload FROM events ORDER BY seq DESC LIMIT 1').fetchone()
        if row and now < self.timestamp(self.decode(row[0]).get('time')):
            raise LabError('Clock precedes recorded history')
        return now

    def current(self, db, approval):
        issued = self.timestamp(approval.get('issued'))
        expires = self.timestamp(approval.get('expires'))
        return issued <= self.clock(db) < expires

    def verify(self, db):
        self.capacity(db)
        for kind, ident, payload, mac in db.execute('SELECT * FROM records'):
            data = self.decode(payload)
            if not hmac.compare_digest(mac, self.sign([kind, ident, data])):
                raise LabError('Tampered approval/journal record')
        previous = '0'*64
        last_time = 0
        for expected, (seq, payload, mac) in enumerate(db.execute('SELECT * FROM events ORDER BY seq'), 1):
            event = self.decode(payload)
            when = self.timestamp(event.get('time'))
            if when < last_time:
                raise LabError('Nonmonotonic journal history')
            last_time = when
            if seq != expected or not hmac.compare_digest(mac, self.sign([seq, previous, event])):
                raise LabError('Tampered journal history')
            previous = mac
        # Detect event deletion independently through a signed head record.
        row = db.execute("SELECT payload FROM records WHERE kind='meta' AND id='head'").fetchone()
        count = expected if 'expected' in locals() else 0
        if not row or json.loads(row[0]) != self.head(db, count, previous):
            raise LabError('Journal head/history mismatch')

    @contextmanager
    def transaction(self):
        for suffix in ('', '-journal', '-wal', '-shm'):
            p = reject_links(self.root/('journal.sqlite'+suffix))
            if p.exists(): regular_file(p, 16*1024*1024)
        path = regular_file(self.root/'journal.sqlite', 16*1024*1024)
        try:
            db = sqlite3.connect(path.as_uri() + '?mode=rw', uri=True, timeout=0.1)
        except sqlite3.Error as exc:
            raise LabError('Journal unavailable') from exc
        try:
            db.execute('PRAGMA trusted_schema=OFF')
            db.execute('PRAGMA synchronous=FULL')
            db.execute('BEGIN IMMEDIATE')
            self.verify(db)
            yield db
            if db.total_changes:
                self.verify(db)
            db.commit()
        except LabError:
            # Preserve the precise policy denial rather than reporting a busy database.
            db.rollback()
            raise
        except (sqlite3.Error, ValueError, TypeError, RecursionError) as exc:
            db.rollback()
            raise LabError('Invalid/busy persistent journal') from exc
        finally:
            db.close()

    def put(self, db, kind, ident, data):
        db.execute('INSERT OR REPLACE INTO records VALUES(?,?,?,?)',
                   (kind, ident, canonical(data).decode(), self.sign([kind, ident, data])))

    def get(self, db, kind, ident):
        row = db.execute('SELECT payload FROM records WHERE kind=? AND id=?', (kind, ident)).fetchone()
        if not row: raise LabError('Missing trusted '+kind)
        return json.loads(row[0])

    def event(self, db, data):
        row = db.execute('SELECT seq,mac FROM events ORDER BY seq DESC LIMIT 1').fetchone()
        seq, previous = (row[0]+1, row[1]) if row else (1, '0'*64)
        data = {**data, 'time': self.clock(db)}
        mac = self.sign([seq, previous, data])
        db.execute('INSERT INTO events VALUES(?,?,?)', (seq, canonical(data).decode(), mac))
        self.put(db, 'meta', 'head', self.head(db, seq, mac))

    def register(self, fixture_id, record):
        if fixture_id not in self.fixture_ids: raise LabError('Synthetic fixtures only')
        with self.transaction() as db:
            if db.execute("SELECT 1 FROM records WHERE kind='fixture' AND id=?", (fixture_id,)).fetchone():
                raise LabError('Fixture already registered')
            self.put(db, 'fixture', fixture_id, record)
            self.event(db, {'event': 'fixture_registered', 'fixture': fixture_id})

    def read(self, kind, ident):
        with self.transaction() as db: return self.get(db, kind, ident)

    def issue(self, fixture_id, operator, ttl=3600):
        if operator != 'SYNTHETIC_ENGINEER_ENG004' or type(ttl) is not int or not 0 < ttl <= 3600:
            raise LabError('Explicit trusted synthetic operator and bounded expiry required')
        with self.transaction() as db:
            f = self.get(db, 'fixture', fixture_id)
            req = MutationRequest(uuid.uuid4().hex, fixture_id, f['sha256'], f['revision']).data()
            issued = self.clock(db)
            record = {'request': req, 'issuer': operator, 'synthetic_only': True, 'nonce': secrets.token_hex(16),
                      'issued': issued, 'expires': issued+ttl, 'limits': LIMITS,
                      'vertices': list(range(8,14)), 'state': 'issued', 'transaction': None}
            self.put(db, 'approval', req['approval_id'], record)
            self.event(db, {'event': 'approval_issued', 'approval': req['approval_id']})
        return req

    def check(self, db, req, transaction=None):
        req = parse_request(req).data()
        a = self.get(db, 'approval', req['approval_id'])
        f = self.get(db, 'fixture', req['fixture_id'])
        if (a['request'] != req or a['synthetic_only'] is not True or a['issuer'] != 'SYNTHETIC_ENGINEER_ENG004'
                or not self.current(db, a) or a['limits'] != LIMITS or a['vertices'] != list(range(8,14))
                or f['sha256'] != req['source_sha256'] or f['revision'] != req['geometry_revision']
                or a['state'] != ('consumed' if transaction else 'issued') or a['transaction'] != transaction):
            raise LabError('Approval expired/revoked/replayed or scope/revision mismatch')
        return a

    def claim(self, request):
        if type(request) is not self.request_type: raise LabError('Typed request required')
        req = request.data()
        with self.transaction() as db:
            a = self.check(db, req)
            for (p,) in db.execute("SELECT payload FROM records WHERE kind='transaction'"):
                t = json.loads(p)
                if t['request']['fixture_id'] != req['fixture_id']:
                    continue
                # A blocked recovery is terminal for automation, never permission to retry.
                if t['state'] == 'blocked':
                    raise LabError('Fixture blocked by unresolved recovery; independent review required')
                if t['state'] not in ('recovery_verified','awaiting_review'):
                    raise LabError('Conflicting unfinished transaction; recovery required')
            ident = uuid.uuid4().hex
            a.update(state='consumed', transaction=ident)
            self.put(db, 'approval', req['approval_id'], a)
            self.put(db, 'transaction', ident, {'id': ident, 'state': 'authorized', 'request': req,
                                               'approval': a, 'evidence': {}, 'pid': os.getpid()})
            self.event(db, {'event': 'authorized_consumed', 'transaction': ident, 'approval': req['approval_id']})
        return ident

    def active(self, ident):
        with self.transaction() as db:
            t = self.get(db, 'transaction', identifier(ident))
            self.check(db, t['request'], ident)
            return t

    def transition(self, ident, state, **evidence):
        with self.transaction() as db:
            t = self.get(db, 'transaction', identifier(ident))
            if state not in TRANSITIONS.get(t['state'], set()):
                raise LabError('Invalid journal transition / no self-acceptance')
            if state not in ('failed','recovery_verified','blocked'):
                self.check(db, t['request'], ident)
            t['state'] = state; t['evidence'].update(evidence)
            self.put(db, 'transaction', ident, t)
            self.event(db, {'event': state, 'transaction': ident, 'evidence': evidence})
            return t

    def revoke(self, ident):
        with self.transaction() as db:
            a = self.get(db, 'approval', identifier(ident))
            a['state'] = 'revoked'; self.put(db, 'approval', ident, a)
            self.event(db, {'event': 'revoked', 'approval': ident})

    def unfinished(self):
        with self.transaction() as db:
            return [json.loads(p) for (p,) in db.execute("SELECT payload FROM records WHERE kind='transaction'")
                    if json.loads(p)['state'] not in ('recovery_verified','blocked','awaiting_review')]
