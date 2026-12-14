"""Fixed engineering trust list. Never delegate grants to payloads."""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import math
from types import MappingProxyType
from bridge.contracts import LabError, regular_file
from geo.spatial import GRID,point


@dataclass(frozen=True)
class Manifest:
    source: str
    kind: str
    sha256: str
    coverage: str
    resolution_m: float | None = None
    version: int = 1
    origin: str = 'RTP synthetic ENG-008 analytical fixtures'
    acquired: str | None = None
    accuracy_m: float | None = None
    terms: str = 'ENG-008 sections 1-2, synthetic qualification only'
    restrictions: str = 'private lab storage, no raw external redistribution or production'
    operations: tuple = ('inspect','sample','derive','store')
    scope: tuple = ('b','c','e')
    bounds: tuple = (90,150,150,210)
    frame: tuple = GRID
    format: str = 'JSON'
    revoked: bool = False


REGISTRY=MappingProxyType({m.source:m for m in (
    Manifest('survey','asphalt XY','f300a018630295627dfefe805564c1f4249c9aa37c06a7dafd273d182e41a36b','listed stations only'),
    Manifest('levels','edge Z','ad20401cbbd1c775dabb1fbceaab9efe0db30cffa02b75a0a7e5966abe0e85cb','listed stations except E right 15'),
    Manifest('raster','comparison DEM','6adcbf21ea131f687d02aab00d2ae7eae4b03bb3e89f1a22af4e59cefc87a1d3','grid centers minus mask and step intervals',10),
)})


def read(manifest,case,operation):
    if (type(manifest) is not Manifest or REGISTRY.get(manifest.source) is not manifest
            or manifest.revoked or case not in manifest.scope or operation not in manifest.operations):
        raise LabError('Denied reference or scope')
    path=Path(__file__).parent/'fixtures'/(manifest.source+'.json')
    with regular_file(path,32768).open('rb') as stream:
        payload=stream.read(32769)
    if hashlib.sha256(payload).hexdigest()!=manifest.sha256:
        raise LabError('Reference integrity')
    data=json.loads(payload)
    return data if manifest.source=='raster' else data[case]


class Grid:
    def __init__(self,case):
        raw=read(REGISTRY['raster'],case,'sample')
        self.values=raw.pop('values')
        if raw!=dict(origin=[90,210],spacing=[10,10],alignment='center',axes=['east','south'],
                     vertical='LAB-Z',unit='m',columns=7,rows=7,nodata=None):
            raise LabError('Unsupported raster')
        self.metadata=raw

    def sample(self,en,method='bilinear',frame=GRID):
        x,y=point(en,2)
        if frame!=GRID or method not in ('nearest','bilinear') or not (90<=x<=150 and 150<=y<=210):
            raise LabError('Unsupported raster frame, method or coverage')
        def weights(t):
            if method=='nearest':
                return [(math.floor(t+.5),1)]
            i=int(t)
            return [(i,1-(t-i)),(i+1,t-i)] if i!=t else [(i,1)]
        cells=[[i,j,a*b] for i,a in weights((210-y)/10) for j,b in weights((x-90)/10)]
        rows={i for i,j,w in cells}
        reason='grade break' if {3,4}<=rows else None
        if any(self.values[i][j] is None for i,j,w in cells):
            reason='nodata'
        return dict(en=list(en),source='raster',method=method,cells=cells,blocked=reason,
                    status='unresolved' if reason else 'observed' if len(cells)==1 else 'derived',
                    height=None if reason else sum(self.values[i][j]*w for i,j,w in cells))
