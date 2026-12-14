"""Fixed synthetic recipes and dependency rules."""
from bridge.contracts import LabError

VIS = [f'LAB_VisualRoad_{i:03}' for i in range(1,7)]
PHY = [f'1ROAD_PHYSICSROAD_{i:03}' for i in range(1,7)]
MATS = ['RoadWhiteLines','RoadNoLines','RoadWhiteLinesCracked','PHYSICS ROAD']
REGIONS = [[0]*2,[1]*2,[0]*8+[1]*8+[2]*9,[0,1],[0],[1]]
PROFILES = {'control':('SIMPLE',0),'simple2':('SIMPLE',2),'simple3':('SIMPLE',3),
            'cat2':('CATMULL_CLARK',2),'cat3':('CATMULL_CLARK',3)}


def catalogue():
    return {key:dict(recipe=1,kind=kind,level=level,boundary='PRESERVE_CORNERS',
                     crease=False,uv_smooth='NONE',offset=-.001,physics_uv='remove',
                     slots=MATS,regions=REGIONS,repeats=[4,2,3],span=['fixed','metric/2','fixed'],
                     layer='RoadUV',follow='LENGTH_AVERAGE',evidence='derived_complete',
                     edit={'stale':'raise last pair 0.125 m','appearance':'V+1',
                           'rebuild':'replace first physics from stale revision'}.get(key))
            for key,(kind,level) in {**PROFILES,**dict.fromkeys(('stale','appearance','rebuild'),('SIMPLE',0))}.items()}


def scope(key):
    return dict(visual=VIS,physics=PHY,protected=['Protected_Sentinel','Shared','original materials'],
                create=PHY if key in PROFILES else [],materials=MATS if key in PROFILES else [],
                edit=VIS if key in PROFILES else [PHY[0] if key=='rebuild' else VIS[0]],
                vertices=[4,5] if key=='stale' else [],max_quads=2048,
                dependency='geometry_only',export=False)


def budget(n,level):
    if type(level)!=int or level not in (0,2,3) or type(n)!=int or not 1<=n<=32:
        raise LabError('Invalid growth inputs')
    k=2**level
    counts=((n*k+1)*(k+1),2*n*k*k+n*k+k,n*k*k,2*n*k*k,4*n)
    if any(a>b for a,b in zip(counts,(2400,4400,2048,4096,128))):
        raise LabError('Geometry budget exceeded')
    return counts


def current(ledger,geometry):
    return ledger['visual_geometry']==geometry and ledger['evidence']=='derived_complete'
