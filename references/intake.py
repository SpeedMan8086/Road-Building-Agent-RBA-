"""Host-only offline intake. Receipt cannot grant processing rights."""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from types import MappingProxyType
import re
import time

from bridge.contracts import LabError, regular_file, reject_links
from mutation.contracts import revision


@dataclass(frozen=True)
class Source:
    name: str
    kind: str
    frame: str
    vertical: str
    units: str
    checksum: str
    version: str = 'synthetic-r1'
    max_bytes: int = 16384
    accuracy: None = None


@dataclass(frozen=True)
class Grant:
    identity: str
    operations: tuple
    expires: int
    revoked: bool = False
    package: str = 'synthetic-009'
    cases: tuple = ('b','c','e')
    bounds: tuple = (90,150,150,210)
    terms: str = 'ENG-009 synthetic only, RTP engineering fixtures'
    destination: str = 'private lab, sanitized synthetic report only'
    max_total: int = 65536


@dataclass(frozen=True)
class Receipt:
    source: Source
    case: str
    acquisition: str
    received_utc: str
    digest: str
    payload: bytes


def _now():
    try:
        value=time.time()
    except (OSError,OverflowError,ValueError) as exc:
        raise LabError('Reference clock unavailable') from exc
    if type(value) not in (int,float) or not 0<=value<2**53:
        raise LabError('Invalid reference clock')
    return value


def _utc_now():
    try:
        return datetime.fromtimestamp(_now(),timezone.utc)
    except (OSError,OverflowError,ValueError) as exc:
        raise LabError('Reference clock outside UTC range') from exc


def _check_receipt_time(stamp):
    if type(stamp)!=str or not stamp.endswith('+00:00'):
        raise LabError('Invalid receipt time')
    try:
        instant=datetime.fromisoformat(stamp)
    except ValueError as exc:
        raise LabError('Invalid receipt time') from exc
    if instant.isoformat()!=stamp or instant>_utc_now():
        raise LabError('Noncanonical or future receipt')


class Intake:
    """Construct only in trusted configuration. No caller-selected paths."""
    def __init__(self, root, sources, acquisition, processing):
        self.root=reject_links(Path(root))
        self.sources=MappingProxyType({s.name:s for s in sources})
        if (not 1<=len(sources)<=8 or len(self.sources)!=len(sources)
                or acquisition.identity==processing.identity):
            raise LabError('Invalid registry')
        self.acquisition=acquisition
        self.processing=processing

    def authorize(self, name, case, operation, grant):
        if (type(name)!=str or not re.fullmatch('[a-z]{1,16}[.](csv|xml)',name)
                or name not in self.sources or grant.revoked or not grant.identity
                or type(grant.expires)!=int or grant.expires<=_now() or not grant.terms or not grant.destination
                or grant.package!='synthetic-009' or grant.bounds!=(90,150,150,210)
                or case not in grant.cases or case not in ('b','c','e')
                or operation not in grant.operations or operation not in ('receive','derive','sample','inspect')
                or not 1<=grant.max_total<=65536):
            raise LabError('Reference grant denied')
        source=self.sources[name]
        if (not 0<source.max_bytes<=16384 or not source.version or not re.fullmatch('[a-f0-9]{64}',source.checksum)
                or (source.kind,source.frame,source.vertical,source.units) not in (
                    ('edges','WGS84 lon lat','ellipsoid','deg deg m'),
                    ('elevation','station','LAB-Z','m'),
                    ('SyntheticDEM','LAB-EN','LAB-Z','m'))):
            raise LabError('Unsupported source metadata')
        return source

    def receive(self,name,case):
        source=self.authorize(name,case,'receive',self.acquisition)
        limit=min(source.max_bytes,self.acquisition.max_total)
        with regular_file(self.root/name,limit).open('rb') as f:
            payload=f.read(limit+1)
        if len(payload)>limit or payload.startswith((b'PK',b'\x1f\x8b')) or b'\0' in payload:
            raise LabError('Oversize or binary container')
        return Receipt(source,case,revision(asdict(self.acquisition)),_utc_now().isoformat(),
                       sha256(payload).hexdigest(),payload)

    def admit(self,receipt,case,operation):
        source=self.authorize(receipt.source.name,case,operation,self.processing)
        self.authorize(source.name,case,'receive',self.acquisition)
        if (case!=receipt.case or operation=='receive' or source!=receipt.source or receipt.acquisition!=revision(asdict(self.acquisition))
                or (operation=='sample' and source.kind!='SyntheticDEM')
                or (operation=='derive' and source.kind=='SyntheticDEM')
                or type(receipt.payload)!=bytes or len(receipt.payload)>min(source.max_bytes,self.processing.max_total)
                or sha256(receipt.payload).hexdigest()!=receipt.digest or receipt.digest!=source.checksum):
            raise LabError('Quarantine integrity or scope mismatch')
        _check_receipt_time(receipt.received_utc)
        return receipt.payload

    def batch(self,case):
        jobs=[(s.name,'sample' if s.kind=='SyntheticDEM' else 'derive') for s in self.sources.values()]
        for name,op in jobs:
            self.authorize(name,case,op,self.processing)
            self.authorize(name,case,'receive',self.acquisition)
        if sum(s.max_bytes for s in self.sources.values())>min(self.processing.max_total,self.acquisition.max_total):
            raise LabError('Package limit')
        receipts=[self.receive(name,case) for name,op in jobs]
        data={r.source.name:self.admit(r,case,op) for r,(_,op) in zip(receipts,jobs)}
        sources={r.source.name:dict(metadata=asdict(r.source),digest=r.digest,size=len(r.payload),
                                    operation=op) for r,(_,op) in zip(receipts,jobs,strict=True)}
        scope=dict(package=self.processing.package,case=case,sources=sources,
                   acquisition=revision(asdict(self.acquisition)),processing=revision(asdict(self.processing)),
                   decisions=[asdict(self.acquisition),asdict(self.processing)],
                   outcome='admitted',expiry_checked=True,revocation_checked=True)
        return data,dict(case=case,scope=scope,utc={r.source.name:r.received_utc for r in receipts})


def verify_admission(case,audit,digest):
    """Re-admit independently before decode. Only the original receipt times vary."""
    if type(audit)!=dict or set(audit)!={'case','scope','utc'} or audit['case']!=case:
        raise LabError('Wrong admission case')
    _,fresh=LAB.batch(case)
    if (revision(audit)!=digest or revision(audit['scope'])!=revision(fresh['scope'])
            or type(audit['utc'])!=dict or set(audit['utc'])!=set(LAB.sources)):
        raise LabError('Admission manifest mismatch')
    for stamp in audit['utc'].values():
        _check_receipt_time(stamp)
    return revision(fresh['scope'])


LAB=Intake(Path(__file__).resolve().parent/'fixtures',(
    Source('survey.csv','edges','WGS84 lon lat','ellipsoid','deg deg m','9edbc0e842c929aa7d66fd8f8057ce4977e757cd9a34a56cef88fc36bc688b90'),
    Source('levels.csv','elevation','station','LAB-Z','m','effaea94c18e6e8f6f147800fcb8b3894155144b5769c824c13de6a683bf1dfd'),
    Source('east.xml','SyntheticDEM','LAB-EN','LAB-Z','m','a210db6365112b2ca5a4c94980c7e22bb427395b1397a2272629613848ad8e35'),
    Source('west.xml','SyntheticDEM','LAB-EN','LAB-Z','m','4d0a1209ca13cc73bdced83634ed0da019f0adc735597f7bc7f37b6dce8711eb')),
    Grant('LAB009-receive',('receive',),1893456000),
    Grant('LAB009-process',('inspect','derive','sample'),1893456000))
