"""Independent boundary evidence fitting in explicitly supplied survey frames."""
from dataclasses import dataclass
import math
from bridge.contracts import LabError
from construction.geometry import finite,point,interpolate,validate_strip,edge_adjust


@dataclass(frozen=True)
class Observation:
    id:str
    side:str
    station:float
    branch:str
    xyz:list
    feature:str
    source:str
    status:str
    locked:list
    uncertainty_m:float|None
    sharp:bool

    def checked(self):
        if (type(self.id)is not str or not self.id or len(self.id)>80 or self.side not in ('left','right') or self.feature!='asphalt_edge'
            or self.source!='SYNTHETIC_ANALYTIC_ENG006' or self.status not in ('verified','observed','missing')
            or type(self.xyz)is not list or type(self.locked)is not list or len(self.xyz)!=3 or len(self.locked)!=3 or any(type(x)is not bool for x in self.locked) or type(self.sharp)is not bool):
            raise LabError('Unsupported observation identity/provenance/feature/status')
        finite(self.station)
        for v,lock in zip(self.xyz,self.locked):
            if v is None:
                if lock or self.status!='missing':raise LabError('Missing locked/verified observation')
            else:
                finite(v)
                if abs(v)>10000:raise LabError('Observation coordinate bound')
        if self.uncertainty_m is not None:
            finite(self.uncertainty_m)
            if not 0<=self.uncertainty_m<=1:raise LabError('Invalid supplied uncertainty')
        return self


@dataclass(frozen=True)
class SurveyFrame:
    kind:str
    length:float
    radius:float
    straight:float
    offset:float
    origin:list
    heading:float
    branch:str
    travel:str

    def checked(self):
        if type(self.origin)is not list or len(self.origin)!=2:raise LabError('Explicit XY frame origin required')
        finite(self.length,self.radius,self.straight,self.offset,self.heading,*self.origin)
        if (self.kind not in ('line','line_arc','arc','s') or self.travel!='increasing_s' or not self.branch
            or not .1<=self.length<=200 or not 1<=self.radius<=100 or len(self.origin)!=2
            or not 0<=self.straight<self.length or abs(self.offset)>30):raise LabError('Ambiguous/unsupported survey frame')
        return self

    def at(self,s):
        finite(s)
        if not -1e-8<=s<=self.length+1e-8:raise LabError('Invalid extrapolation')
        if self.kind=='line':x,y,h=s,0.,0.
        elif self.kind=='line_arc':
            a=max(0.,s-self.straight)/self.radius
            x=min(s,self.straight)+self.radius*math.sin(a);y=self.radius*(1-math.cos(a));h=a
        elif self.kind=='arc':a=s/self.radius;x,y,h=self.radius*math.sin(a),self.radius*(1-math.cos(a)),a
        else:
            u=s/self.length;x,y,h=s,self.offset*(3*u*u-2*u*u*u),math.atan2(6*self.offset*u*(1-u),self.length)
        c,sn=math.cos(self.heading),math.sin(self.heading)
        center=(self.origin[0]+c*x-sn*y,self.origin[1]+sn*x+c*y);h+=self.heading
        return center,(-math.sin(h),math.cos(h)),(math.cos(h),math.sin(h))


def curve_value(xs,ys,s,method,sharp=()):
    if s<xs[0]-1e-8 or s>xs[-1]+1e-8:raise LabError('Missing endpoint; extrapolation denied')
    if s in xs:return ys[xs.index(s)]
    params=sorted([*xs,s]);values=[ys[xs.index(x)] if x in xs else 0. for x in params]
    anchors=[i for i,x in enumerate(params) if x in xs]
    return interpolate(params,values,anchors,method=method,sharp=[params.index(x) for x in sharp])[params.index(s)]


def cross_section(left,right,frame,s):
    c,n,t=frame.at(s);d=[a-b for a,b in zip(left,right)]
    width=sum(d[j]*n[j] for j in (0,1));skew=sum(d[j]*t[j] for j in (0,1))
    if not .1<=width<=30 or abs(skew)>1e-5:raise LabError('Unresolved reversed/ambiguous/skew section')
    if frame.kind in ('arc','line_arc') and (frame.kind=='arc' or s>frame.straight):
        inward=sum((left[j]-c[j])*n[j] for j in (0,1))
        if inward>=frame.radius-.1:raise LabError('Impossible inward offset')
    bank=math.atan2(d[2],width)
    if abs(bank)>.35:raise LabError('Unsupported crossfall')
    return {'width':width,'skew':skew,'plan_separation':math.hypot(*d[:2]),'edge_length_3d':math.dist(left,right),'delta_z':d[2],'bank':bank,
            'left_offset':sum((left[j]-c[j])*n[j] for j in (0,1)), 'right_offset':sum((right[j]-c[j])*n[j] for j in (0,1)),
            'midpoint_offset':sum(((left[j]+right[j])/2-c[j])*n[j] for j in (0,1)),'center_z':(left[2]+right[2])/2}


def asymmetric(left,right,target_width,frame,s,mode='lock_z',locked=()):
    cross_section(left,right,frame,s)
    return edge_adjust(left,right,target_width,metric='horizontal',anchor='left',mode=mode,locked=locked)


def constrain(current,proposed,mode,protected=()):
    if mode not in ('horizontal','vertical') or len(current)!=len(proposed):raise LabError('Unsupported axis reconstruction')
    axes=(0,1) if mode=='horizontal' else (2,);result=[]
    for i,(old,new) in enumerate(zip(current,proposed)):
        old=point(old);new=point(new)
        if any(abs(old[j]-new[j])>1e-5 for j in range(3) if j not in axes):raise LabError('Conflicting locked coordinates')
        if i in protected and math.dist(old,new)>1e-5:raise LabError('Protected anchor would move')
        result.append(tuple(old[j] if j not in axes or i in protected else new[j] for j in range(3)))
    return result


def elevation_constraint(left,right,center,bank,locked=()):
    finite(center,bank);width=math.dist(left[:2],right[:2])
    if width<.1 or abs(bank)>.35:raise LabError('Invalid camber constraint')
    targets=(center+width*math.tan(bank)/2,center-width*math.tan(bank)/2)
    out=[list(left),list(right)]
    for i,z in enumerate(targets):
        if i in locked and abs(out[i][2]-z)>1e-5:raise LabError('Conflicting elevation/banking anchor')
        out[i][2]=z
    return out


class BoundaryFit:
    def __init__(self,evidence):
        if set(evidence)!= {'frame','observations','method','gap'}:raise LabError('Unsupported evidence fields')
        try:self.frame=SurveyFrame(**evidence['frame']).checked()
        except LabError:raise
        except (TypeError,ValueError) as exc:raise LabError('Malformed survey frame') from exc
        self.method=evidence['method'];self.gap=evidence['gap']
        if self.method not in ('linear','cubic') or not 4<=len(evidence['observations'])<=128:raise LabError('Evidence bounds')
        try:self.observations=[Observation(**x).checked() for x in evidence['observations']]
        except LabError:raise
        except (TypeError,ValueError) as exc:raise LabError('Malformed observation contract') from exc
        if len({o.id for o in self.observations})!=len(self.observations):raise LabError('Duplicate/conflicting observation ID')
        self.channels={};self.mandatory=set();self.ledger=[]
        if self.gap is not None:
            g=self.gap
            if (set(g)!= {'side','component','start','end','hypothesis','review_required'} or g['side'] not in ('left','right') or g['component']!=2
                or g['hypothesis']!='linear' or g['review_required'] is not True or not 0<g['start']<g['end']<self.frame.length
                or g['end']-g['start']>10):raise LabError('Unbounded/unsupported provisional gap')
        for side in ('left','right'):
            obs=[o for o in self.observations if o.side==side]
            xs=[o.station for o in obs]
            if len(xs)<2 or xs[0]!=0 or abs(xs[-1]-self.frame.length)>1e-8 or any(b<=a for a,b in zip(xs,xs[1:])):raise LabError('Boundary ordering/coverage conflict')
            offsets=[];zs=[];zx=[];sharp=[]
            for o in obs:
                if o.branch!=self.frame.branch or o.xyz[0] is None or o.xyz[1] is None:raise LabError('Unresolved correspondence or missing horizontal boundary')
                c,n,t=self.frame.at(o.station);d=[o.xyz[i]-c[i] for i in (0,1)]
                if abs(sum(d[i]*t[i] for i in (0,1)))>1e-5:raise LabError('Observation has longitudinal skew / wrong station')
                offset=sum(d[i]*n[i] for i in (0,1))
                if (side=='left' and offset<=0) or (side=='right' and offset>=0):raise LabError('Reversed/crossing boundary')
                offsets.append(offset);self.mandatory.add(o.station)
                if o.sharp:sharp.append(o.station)
                if o.xyz[2] is not None:zx.append(o.station);zs.append(o.xyz[2])
                elif self.gap is None or side!=self.gap['side'] or not self.gap['start']<o.station<self.gap['end']:raise LabError('Unresolved missing elevation')
            if self.gap and side==self.gap['side']:
                interior=[o for o in obs if self.gap['start']<o.station<self.gap['end']]
                if not interior or any(o.xyz[2] is not None for o in interior):raise LabError('Gap hypothesis conflicts with observed interior elevation')
                for end in (self.gap['start'],self.gap['end']):
                    if not any(o.station==end and o.xyz[2] is not None and o.locked[2] and o.status=='verified' for o in obs):raise LabError('Provisional gap lacks reliable supporting anchors')
            self.channels[side]=(xs,offsets,zx,zs,sharp)
        self.mandatory=sorted(self.mandatory)

    def pair(self,s,edit=None):
        c,n,t=self.frame.at(s);pair=[]
        for side in ('left','right'):
            xs,offsets,zx,zs,sharp=self.channels[side]
            offset=curve_value(xs,offsets,s,self.method,sharp)
            g=self.gap
            if g and side==g['side'] and g['start']<s<g['end']:
                a,b=g['start'],g['end'];z=zs[zx.index(a)]+(zs[zx.index(b)]-zs[zx.index(a)])*(s-a)/(b-a)
            else:z=curve_value(zx,zs,s,self.method,[x for x in sharp if x in zx])
            pair.append((c[0]+offset*n[0],c[1]+offset*n[1],z))
        metrics=cross_section(*pair,self.frame,s)
        if edit:
            pair=list(asymmetric(*pair,metrics['width']+.4,self.frame,s,edit))
            for o in self.observations:
                if abs(o.station-s)<1e-10:
                    p=pair[0 if o.side=='left' else 1]
                    if any(lock and abs(p[j]-o.xyz[j])>1e-8 for j,lock in enumerate(o.locked)):raise LabError('Asymmetric edit conflicts with protected observation component')
        return pair

    def provenance(self,stations):
        rows=[]
        for i,s in enumerate(stations):
            links={}
            for side in ('left','right'):
                obs=[o for o in self.observations if o.side==side]
                prev=max((o for o in obs if o.station<=s),key=lambda o:o.station)
                nxt=min((o for o in obs if o.station>=s),key=lambda o:o.station)
                links[side]=list(dict.fromkeys((prev.id,nxt.id)))
            gap=self.gap;provisional=bool(gap and gap['start']<s<gap['end'])
            rows.append({'geometry_id':f'section-{i:04d}','parameter':s,'sources':links,'status':'provisional' if provisional else 'derived',
                         'review_required':True,'missing_property':gap['side']+'_z' if provisional else None,'uncertainty_m':None})
        return {'schema_version':1,'candidate_status':'provisional' if self.gap else 'derived_complete','review_required':True,
                'observed_ids':[o.id for o in self.observations],'gap':self.gap,'stations':rows}

    def build(self,edit=None,max_faces=256,uniform=None):
        if type(max_faces)is not int or not 1<=max_faces<=256:raise LabError('Sampling budget')
        stations=set(self.mandatory)
        if uniform is not None:
            finite(uniform)
            if uniform<=0 or math.ceil(self.frame.length/uniform)>max_faces:raise LabError('Uniform budget')
            count=math.ceil(self.frame.length/uniform);stations.update(self.frame.length*i/count for i in range(count+1))
        else:
            def refine(a,b,depth):
                pa,pb=self.pair(a,edit),self.pair(b,edit);ma,mb=cross_section(*pa,self.frame,a),cross_section(*pb,self.frame,b)
                error=0.
                for t in (.25,.5,.75):
                    p=self.pair(a+(b-a)*t,edit)
                    error=max(error,*(math.dist(p[side],[pa[side][j]*(1-t)+pb[side][j]*t for j in range(3)]) for side in (0,1)))
                split=(error>.01 or b-a>4 or abs(ma['width']-mb['width'])>.2 or abs(ma['center_z']-mb['center_z'])>.2 or abs(ma['bank']-mb['bank'])>.03)
                if split:
                    if depth>=18 or len(stations)>max_faces:raise LabError('Adaptive fidelity exceeds budget')
                    mid=(a+b)/2;stations.add(mid);refine(a,mid,depth+1);refine(mid,b,depth+1)
            for a,b in zip(self.mandatory,self.mandatory[1:]):refine(a,b,0)
        stations=sorted(stations)
        if len(stations)-1>max_faces:raise LabError('Station budget')
        vertices=[p for s in stations for p in self.pair(s,edit)];faces=[(i,i+1,i+3,i+2) for i in range(0,len(vertices)-2,2)]
        validate_strip(vertices,faces)
        return vertices,faces,stations,self.provenance(stations)


def connect(old,old_faces,vertices,faces):
    if len(old)!=4 or old_faces!=[(0,1,3,2)] or any(math.dist(a,b)>1e-5 for a,b in zip(old[-2:],vertices[:2])):raise LabError('Unresolved protected seam discrepancy')
    result=list(old)+list(vertices[2:]);quads=list(old_faces)+[tuple(i+2 for i in f) for f in faces]
    validate_strip(result,quads);return result,quads
