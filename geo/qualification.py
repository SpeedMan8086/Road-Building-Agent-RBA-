"""Numerical controls and controlled-denial evidence for the fixed fixtures."""
from dataclasses import replace
import math
from bridge.contracts import LabError
from geo.plans import Conflict,fuse
from geo.sources import REGISTRY,read,Grid
from geo.spatial import geographic,register


def numerical():
    _,report=register()
    checks=[]
    for p,q in [((0,0,10),(0,0,10)),((.001,0,0),(111.31949078762194,0,-.0009714458179684094))]:
        actual=geographic(p)
        inverse=geographic(q,inverse=True)
        error=math.dist(actual,q)
        if error>1e-7 or math.dist(inverse[:2],p[:2])>1e-10 or abs(inverse[2]-p[2])>1e-7:
            raise LabError('Failed tangent oracle')
        checks.append(dict(input=p,expected=q,actual=actual,error_m=error,inverse=inverse))
    grid=Grid('b')
    samples=[]
    for x,y,expected in [(90,210,-4),(95,205,-2.5),(110,180,4),(110,170,10),
                         (150,150,18),(135,155,None),(110,175,None),(95,205,-1)]:
        sample=grid.sample((x,y),'nearest' if expected==-1 else 'bilinear')
        if sample['height']!=expected:
            raise LabError('Failed raster oracle')
        samples.append(dict(sample,expected=expected))
    survey=REGISTRY['survey']
    xy=read(survey,'c','derive')
    z=read(REGISTRY['levels'],'c','derive')
    denied={}
    for name,attempt in {
        'unapproved':lambda:read(replace(survey,terms=''),'b','derive'),
        'redistribute':lambda:read(survey,'c','redistribute'),
        'vertical':lambda:grid.sample((95,205),frame=('LAB-EN','E,N,H','m','MSL')),
        'branch':lambda:fuse('c',[dict(xy[0],branch='adjacent'),*xy[1:]],z),
        'paint':lambda:fuse('c',[dict(xy[0],feature='paint'),*xy[1:]],z),
        'side':lambda:fuse('c',xy,[dict(z[0],side='right'),*z[1:]]),
        'conflict':lambda:fuse('c',xy,[*z,dict(z[0],height=4)]),
        'missing XY':lambda:fuse('c',xy[1:],z),
        'unbounded Z':lambda:fuse('c',xy,z[1:]),
    }.items():
        try:
            attempt()
        except LabError as exc:
            denied[name]=exc.record if isinstance(exc,Conflict) else str(exc)
        else:
            raise LabError('Expected refusal '+name)
    return dict(registration=report,geographic=checks,grid=grid.metadata,samples=samples,denied=denied)
