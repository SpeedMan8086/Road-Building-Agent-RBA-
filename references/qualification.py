"""Held-out PROJ controls and representative raster acceptance."""
import math
from pathlib import Path
from boundary.validation import stats
from bridge.contracts import bounded_json, LabError
from geo.spatial import register
from geo.sources import REGISTRY, read
from references.intake import LAB
from references.spatial import SITE
from references.adapters import Mosaic
from references.plans import catalogue


def numerical():
    controls=bounded_json(Path(__file__).parent/'fixtures/controls.json',4096)
    _,sheet=register()
    rows=[]
    for i,(p,truth) in enumerate(controls):
        actual=SITE.forward(p)
        inverse=SITE.inverse(truth)
        if (math.dist(actual,truth)>1e-7 or math.dist(inverse[:2],p[:2])>1e-10
                or abs(inverse[2]-p[2])>1e-7):
            raise LabError('Tangent control failed')
        rows.append(dict(role='control' if i<3 else 'held_out',input=p,expected=truth,actual=actual,
                         residual=[a-b for a,b in zip(actual,truth)],inverse=inverse,
                         inverse_residual=[a-b for a,b in zip(inverse,p)]))
    grid=Mosaic(LAB.batch('b')[0])
    samples=[]
    for x,y,expected in [(90,210,-4),(95,205,-2.5),(110,180,4),(110,170,10),
                         (150,150,18),(135,155,None),(110,175,None),(95,205,-1),
                         (120,200,1),(125,195,2.5)]:
        sample=grid.sample((x,y),'nearest' if expected==-1 else 'bilinear')
        if sample['height']!=expected:
            raise LabError('Raster qualification failed')
        samples.append(dict(sample,expected=expected))
    residuals={}
    for name,p in catalogue().items():
        observations=p['evidence']['observations']
        raw=read(REGISTRY['survey'],p['case'],'inspect')
        residuals[name]=stats([math.dist([100+o['xyz'][1],200-o['xyz'][0]],r['en'])
                               for o,r in zip(observations,raw,strict=True)])
        if residuals[name]['max']>1e-7:
            raise LabError('Survey control mismatch')
    return dict(rows=rows,registration=sheet,samples=samples,survey_error_m=residuals,
                errors_m={role:stats([math.hypot(*r['residual']) for r in rows if r['role']==role])
                          for role in ('control','held_out')})
