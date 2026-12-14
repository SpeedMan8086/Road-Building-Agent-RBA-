"""ENG-008 point roles and lossless handoff into ENG-006."""
from dataclasses import asdict,dataclass
from typing import Literal
from collections import defaultdict
from bridge.contracts import LabError
from mutation.contracts import revision
from boundary.fixtures.oracle import datum
from boundary.geometry import BoundaryFit
from geo.spatial import register,point
from geo.sources import REGISTRY,read

CASES={'irregular':'b','hairpin':'c','provisional':'e'}
ROAD='LAB_VisualRoad_Geo'
GUARD='1ROAD_PHYSICSROAD_SENTINEL'
ALIAS='Shared_Guard'
MAT='RoadWhiteLines'


@dataclass(frozen=True)
class Property:
    id: str
    source: str
    branch: str
    station: float
    feature: Literal['asphalt_edge','paint','axis','section','surface']
    side: str
    component: Literal['XY','Z','width','crossfall','bank','grade','midpoint','irregularity']
    value: list | float | None
    status: Literal['observed','verified_fixture_anchor','derived','provisional','conflicting','unresolved']
    method: str
    derived_from: tuple = ()
    uncertainty_m: float | None = None
    review_required: bool = True


@dataclass(frozen=True)
class Package:
    case: str
    evidence: dict
    provenance: dict

    def plan(self):
        return dict(case=self.case,target=ROAD,edit=None,append_existing=False,max_faces=256,
                    evidence=self.evidence,evidence_sha256=revision(self.evidence),
                    provenance_sha256=revision(self.provenance),transform_revision=revision(self.provenance['registration']),
                    manifests=self.provenance['manifests'],hypothesis=self.provenance['hypothesis'],
                    material=MAT,uv='RoadUV',meters_per_repeat=4,oracle='ENG-008-r1')


class Conflict(LabError):
    def __init__(self,claims):
        self.record=dict(status='conflicting',claims=claims,review_required=True)
        super().__init__('Conflicting evidence, construction blocked')


def fuse(case,survey,levels,permit_gap=False):
    """Pure analysis. Only catalogue() output is approvable."""
    if case not in CASES.values() or not 4<=len(survey)<=128 or len(levels)>128:
        raise LabError('Unknown case or source bounds')
    frame=datum(case)
    transform,report=register()
    groups=defaultdict(list)
    for row in levels:
        groups[row['id']].append(row)
    observations=[]
    properties=[]
    support=[]
    missing=[]
    for row in survey:
        key=row['id']
        side,s=row['side'],row['station']
        if (row['feature']!='asphalt_edge' or row['branch']!=frame['branch'] or
                side not in ('left','right') or not key.startswith(case+'-'+side+'-')):
            raise LabError('Paint, ambiguous side or wrong branch')
        point([s],1)
        point(row['en'],2)
        x,y,_=transform.map((*row['en'],0))
        matches=groups.pop(key,[])
        if len(matches)>1 or any(any(r[k]!=row[k] for k in ('side','station','branch','feature')) for r in matches):
            raise Conflict([row,*matches])
        z=matches[0]['height'] if matches else None
        if matches:
            point([z],1)
        else:
            missing.append((side,s))
        if side=='right' and s in (10,20) and matches:
            support.append(key+':Z')
        sharp=case=='b' and s in (10,12,14,28,30,32)
        observations.append(dict(id=key,station=s,side=side,branch=row['branch'],xyz=[x,y,z],
                                 feature='asphalt_edge',source='SYNTHETIC_ANALYTIC_ENG006',
                                 status='missing' if z is None else 'verified',locked=[True,True,z is not None],
                                 uncertainty_m=None,sharp=sharp))
        for component,value,source,method in [('XY',[x,y],'survey','registered EN'),('Z',z,'levels','same LAB-Z')]:
            properties.append(asdict(Property(key+':'+component,source,row['branch'],s,'asphalt_edge',side,
                                              component,value,'verified_fixture_anchor' if value is not None else 'unresolved',
                                              method,(source+'/'+key,) if value is not None else ())))
    expected={r['id'] for r in read(REGISTRY['survey'],case,'inspect')}
    if {r['id'] for r in survey}!=expected:
        raise LabError('Missing XY or unregistered control')
    if groups:
        raise LabError('Unmatched elevations')
    gap=hypothesis=None
    if missing:
        if case!='e' or permit_gap is not True or missing!=[('right',15)] or len(support)!=2:
            raise LabError('Unresolved missing elevation')
        gap=dict(side='right',component=2,start=10.,end=20.,hypothesis='linear',review_required=True)
        hypothesis=dict(**gap,property='right Z',support=support,status='provisional',
                        assumption='constant right grade on straight gap',alternative='leave open pending measurement')
    evidence=dict(frame=frame,observations=observations,method='linear' if case=='b' else 'cubic',gap=gap)
    BoundaryFit(evidence)
    provenance=dict(schema=1,registration=report,properties=properties,hypothesis=hypothesis,
                    manifests={k:asdict(m) for k,m in REGISTRY.items()},raw=dict(survey=survey,levels=levels),
                    coverage=dict(XY=len(survey),Z=len(levels)),units='m, rad, dimensionless grade',
                    correspondence='increasing survey parameter on explicit branch',conflicts=[])
    return Package(case,evidence,provenance)


def package(case):
    return fuse(case,read(REGISTRY['survey'],case,'derive'),read(REGISTRY['levels'],case,'derive'),case=='e')


def catalogue():
    return {name:package(case).plan() for name,case in CASES.items()}


def scope(plan_id):
    if plan_id not in CASES:
        raise LabError('Unclassified creation')
    return dict(create_objects=[ROAD,'Evidence_Record'],edit_objects=[],protected_objects=[GUARD,ALIAS,'Protected_Sentinel'],
                locked_axes=['all existing','all observed components'],new_data_only=True,review_required=True)


def dependencies(rows,hypothesis):
    """Component lineage for persisted sections, including adjacent grades."""
    records=[]
    previous=[]
    previous_gap=False
    for row in rows:
        ids=row['sources']
        xy=[key+':XY' for side in ids.values() for key in side]
        gap=row['status']=='provisional'
        z=[key+':Z' for side in ids.values() for key in side]
        if gap:
            z=[key+':Z' for key in ids['left']]+hypothesis['support']
        values={}
        for name,links in [('width',xy),('midpoint',xy+z),('bank',xy+z),('crossfall',xy+z),
                           ('grade',previous+xy+z if previous else [])]:
            if links:
                provisional=(gap and name!='width') or (previous_gap and name=='grade')
                values[name]=dict(status='provisional' if provisional else 'derived',
                                  bracketing_components=list(dict.fromkeys(links)),review_required=True)
        records.append(dict(section=row['geometry_id'],properties=values))
        previous=xy+z
        previous_gap=gap
    return records
