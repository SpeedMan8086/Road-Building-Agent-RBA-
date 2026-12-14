"""Two distinct metric experiments. No geoid or datum conversions."""
from dataclasses import dataclass, asdict
import math
from bridge.contracts import LabError
from boundary.validation import stats

GRID = ('LAB-EN', 'E,N,H', 'm', 'LAB-Z')
GEO = ('WGS84', 'lon,lat,h', 'deg,deg,m', 'ellipsoid')
TIES = (((100,200),(0,0)), ((110,200),(0,10)), ((100,190),(10,0)))
CHECKS = (((107,196,3),(4,7,3)), ((95,160,-1),(40,-5,-1)))


def point(p, n, bound=500):
    if (not isinstance(p, (tuple,list)) or len(p)!=n or
            any(type(x) not in (int,float) or not -bound<=x<=bound for x in p)):
        raise LabError('Invalid coordinate or extent')
    return p


def geographic(p, *, inverse=False, frame=GEO):
    """WGS84 equator tangent plane, origin 0,0,0. ENU = Y,Z,X-a."""
    if frame!=GEO:
        raise LabError('Unsupported geographic reference')
    a=6378137.
    f=1/298.257223563
    e=f*(2-f)
    if inverse:
        y,z,up=point(p,3,2000)
        x=up+a
        r=math.hypot(x,y)
        lat=math.atan2(z,r*(1-e))
        for _ in range(6):
            n=a/math.sqrt(1-e*math.sin(lat)**2)
            lat=math.atan2(z+e*n*math.sin(lat),r)
        p=(math.degrees(math.atan2(y,x)),math.degrees(lat),r/math.cos(lat)-n)
    lon,lat,h=point(p,3)
    if max(abs(lon),abs(lat))>.01:
        raise LabError('Outside tangent experiment')
    if inverse:
        return p
    u,v=map(math.radians,(lon,lat))
    n=a/math.sqrt(1-e*math.sin(v)**2)
    return ((n+h)*math.cos(v)*math.sin(u), (n*(1-e)+h)*math.sin(v),
            (n+h)*math.cos(v)*math.cos(u)-a)


@dataclass(frozen=True)
class Registration:
    origin: tuple
    local: tuple
    cosine: float
    sine: float

    def map(self,p,*,inverse=False,frame=GRID):
        if frame!=GRID:
            raise LabError('Unsupported grid reference')
        x,y,h=point(p,3)
        a,b,s=self.origin,self.local,self.sine
        if inverse:
            a,b,s=b,a,-s
        x,y=x-a[0],y-a[1]
        result=(b[0]+self.cosine*x-s*y,b[1]+s*x+self.cosine*y,h)
        east,north,_=p if inverse else result
        if not -10<=east<=50 or not -10<=north<=50:
            raise LabError('Outside registered local domain')
        return result


def register(ties=TIES,checks=CHECKS):
    if not 3<=len(ties)<=16 or not 1<=len(checks)<=16:
        raise LabError('Control count')
    for p,q in ties:
        point(p,2)
        point(q,2)
    (a,b),(c,d),(g,h)=ties[:3]
    def basis(o,p,q):
        x,y=p[0]-o[0],p[1]-o[1]
        u,v=q[0]-o[0],q[1]-o[1]
        size=math.hypot(x,y)
        det=x*v-y*u
        if min(size,math.hypot(u,v))<1 or abs(det)<.01*size*math.hypot(u,v):
            raise LabError('Ill-conditioned registration')
        return x/size,y/size,det
    x,y,i=basis(a,c,g)
    u,v,j=basis(b,d,h)
    if i*j<=0:
        raise LabError('Mirrored controls')
    t=Registration(tuple(a),tuple(b),x*u+y*v,x*v-y*u)
    def residuals(rows,inverse=False):
        vectors=[]
        for p,q in rows:
            if inverse:
                p,q=q,p
            mapped=t.map(p,inverse=inverse)
            vectors.append([v-w for v,w in zip(mapped,point(q,3))])
        summary=stats([math.hypot(*r) for r in vectors])
        if summary['max']>1e-8:
            raise LabError('Excess residual or unauthorized scale')
        return dict(summary,vectors=vectors)
    if any(tuple(p[:2]) in [tuple(a) for a,b in ties] for p,q in checks):
        raise LabError('Checkpoint reused')
    return t,dict(mapping=asdict(t),scale=1,angle_rad=math.atan2(t.sine,t.cosine),
                  controls=residuals([((*p,0),(*q,0)) for p,q in ties]),
                  held_out=residuals(checks),inverse=residuals(checks,True))
