"""WGS84 synthetic local tangent frame. Never interpret LAB-Z as ellipsoid h."""
import math
from dataclasses import dataclass
from geo.spatial import point,GEO
from bridge.contracts import LabError

A=6378137.
F=1/298.257223563
E2=F*(2-F)


def ecef(p):
    lon,lat,h=point(p,3,5000)
    if abs(lon)>180 or abs(lat)>80:
        raise LabError('Unsupported geographic extent')
    u,v=math.radians(lon),math.radians(lat)
    r=A/math.sqrt(1-E2*math.sin(v)**2)
    return ((r+h)*math.cos(v)*math.cos(u),(r+h)*math.cos(v)*math.sin(u),
            (r*(1-E2)+h)*math.sin(v))


@dataclass(frozen=True)
class Tangent:
    origin: tuple
    frame: tuple = GEO

    def __post_init__(self):
        if self.frame!=GEO or type(self.origin)!=tuple:
            raise LabError('Unsupported datum, axes or units')
        ecef(self.origin)

    def basis(self):
        u,v=map(math.radians,self.origin[:2])
        x,y=math.cos(u),math.sin(u)
        a,b=math.cos(v),math.sin(v)
        return ((-y,x,0),(-b*x,-b*y,a),(a*x,a*y,b))

    def forward(self,p):
        delta=[a-b for a,b in zip(ecef(p),ecef(self.origin))]
        return point([math.sumprod(row,delta) for row in self.basis()],3,2000)

    def inverse(self,p):
        point(p,3,2000)
        x,y,z=[o+math.sumprod(row,p) for o,row in zip(ecef(self.origin),zip(*self.basis()))]
        r=math.hypot(x,y)
        v=math.atan2(z,r*(1-E2))
        for _ in range(8):
            n=A/math.sqrt(1-E2*math.sin(v)**2)
            v=math.atan2(z+E2*n*math.sin(v),r)
        result=[math.degrees(math.atan2(y,x)),math.degrees(v),r/math.cos(v)-n]
        if math.dist(self.forward(result),p)>1e-7:
            raise LabError('Inverse residual')
        return result


SITE=Tangent((140.,35.,50.))
