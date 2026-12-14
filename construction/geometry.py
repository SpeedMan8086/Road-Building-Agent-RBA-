"""Bounded deterministic SI geometry. No Blender, file or authorization operations."""
from dataclasses import dataclass
import math
from bridge.contracts import LabError


def finite(*values):
    for x in values:
        if type(x) not in (int,float) or not math.isfinite(x):raise LabError('Finite numeric parameters required')


def point(p):
    if not isinstance(p,(list,tuple)) or len(p)!=3:raise LabError('Expected XYZ point')
    finite(*p)
    if max(map(abs,p))>10000:raise LabError('Synthetic coordinate bounds')
    return tuple(float(x) for x in p)


def frame(heading):
    finite(heading)
    return (math.cos(heading),math.sin(heading)),(-math.sin(heading),math.cos(heading))


def section(center,width,heading,bank=0.):
    c=point(center);finite(width,heading,bank)
    if not .01<=width<=30 or abs(bank)>.35:raise LabError('Width/bank outside synthetic range')
    _,l=frame(heading);dz=width*math.tan(bank)/2
    return [(c[0]+s*width*l[0]/2,c[1]+s*width*l[1]/2,c[2]+s*dz) for s in (1,-1)]


def seed(origin,heading,width,length):
    finite(length)
    if not .01<=length<=100:raise LabError('Invalid seed length')
    c=point(origin);t,_=frame(heading)
    return section(c,width,heading)+section((c[0]+length*t[0],c[1]+length*t[1],c[2]),width,heading),[(0,1,3,2)]


def edge_adjust(left,right,target,*,metric='horizontal',anchor='midpoint',mode='lock_z',locked=()):
    l,r=point(left),point(right);finite(target)
    if not .01<=target<=30 or metric not in ('horizontal','3d') or anchor not in ('midpoint','left','right'):
        raise LabError('Invalid edge metric/anchor/target')
    if mode not in ('lock_z','keep_bank') or any(x not in ('x','y','z') for x in locked):raise LabError('Invalid constraints')
    delta=[l[i]-r[i] for i in range(3)];horizontal=math.hypot(*delta[:2])
    if horizontal<1e-9:raise LabError('Ambiguous vertical cross-section')
    if metric=='3d':
        if mode!='keep_bank':raise LabError('3D length requires explicit direction-preserving mode')
        factor=target/math.sqrt(sum(x*x for x in delta));d=[x*factor for x in delta]
    else:
        factor=target/horizontal;d=[delta[0]*factor,delta[1]*factor,delta[2] if mode=='lock_z' else delta[2]*factor]
    if anchor=='left':a=list(l);b=[l[i]-d[i] for i in range(3)]
    elif anchor=='right':b=list(r);a=[r[i]+d[i] for i in range(3)]
    else:
        c=[(l[i]+r[i])/2 for i in range(3)];a=[c[i]+d[i]/2 for i in range(3)];b=[c[i]-d[i]/2 for i in range(3)]
    for axis in locked:
        i='xyz'.index(axis)
        if a[i]!=l[i] or b[i]!=r[i]:raise LabError('Incompatible locked component')
    return tuple(a),tuple(b)


def bank_section(left,right,angle,*,locked=()):
    l,r=point(left),point(right);finite(angle)
    if abs(angle)>.35:raise LabError('Bank outside synthetic range')
    w=math.hypot(l[0]-r[0],l[1]-r[1]);z=(l[2]+r[2])/2
    if w<.01:raise LabError('Zero horizontal width')
    a=(l[0],l[1],z+w*math.tan(angle)/2);b=(r[0],r[1],z-w*math.tan(angle)/2)
    if 'z' in locked and (a[2]!=l[2] or b[2]!=r[2]):raise LabError('Bank conflicts with locked Z')
    if any(k not in ('x','y','z') for k in locked):raise LabError('Unknown axis lock')
    return a,b


def extrude(vertices,faces,edge,displacement,width,heading,*,reference='world'):
    if reference!='world' or tuple(edge)!=(len(vertices)-2,len(vertices)-1):raise LabError('Ordered terminal edge/world frame required')
    if not faces or tuple(faces[-1][-2:])!=(edge[1],edge[0]):raise LabError('Not a terminal quad strip')
    d=point(displacement)
    if math.hypot(d[0],d[1])<.01:raise LabError('Degenerate extrusion')
    l,r=vertices[edge[0]],vertices[edge[1]]
    c=tuple((l[i]+r[i])/2+d[i] for i in range(3))
    pair=section(c,width,heading)
    v=[tuple(p) for p in vertices]+pair;f=[tuple(x) for x in faces]+[(edge[0],edge[1],len(v)-1,len(v)-2)]
    validate_strip(v,f)
    return v,f


def slopes(xs,ys):
    n=len(xs);h=[xs[i+1]-xs[i] for i in range(n-1)];d=[(ys[i+1]-ys[i])/h[i] for i in range(n-1)]
    if n==2:return [d[0],d[0]]
    out=[0.]*n
    for i in range(1,n-1):
        if d[i-1]*d[i]>0:
            w1=2*h[i]+h[i-1];w2=h[i]+2*h[i-1]
            out[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    for index,a,b,ha,hb in [(0,d[0],d[1],h[0],h[1]),(-1,d[-1],d[-2],h[-1],h[-2])]:
        value=((2*ha+hb)*a-ha*b)/(ha+hb)
        if value*a<=0:value=0.
        elif a*b<0 and abs(value)>3*abs(a):value=3*a
        out[index]=value
    return out


def linear_value(a,b,t):
    return a+(b-a)*t


def interpolate(parameters,values,anchors,*,method='linear',sharp=()):
    if method not in ('linear','cubic') or len(parameters)!=len(values) or not 2<=len(values)<=1024:raise LabError('Invalid interpolation arrays/method')
    finite(*parameters,*values)
    if any(b<=a for a,b in zip(parameters,parameters[1:])):raise LabError('Parameters must strictly increase')
    if (list(anchors)!=sorted(set(anchors)) or not anchors or anchors[0]!=0 or anchors[-1]!=len(values)-1
            or any(type(i)is not int or not 0<=i<len(values) for i in anchors) or any(i not in anchors for i in sharp)):
        raise LabError('Invalid verified anchors/sharp transitions')
    xs=[parameters[i] for i in anchors];ys=[values[i] for i in anchors];ms=slopes(xs,ys);out=list(values)
    for k,(a,b) in enumerate(zip(anchors,anchors[1:])):
        h=xs[k+1]-xs[k]
        for i in range(a+1,b):
            t=(parameters[i]-xs[k])/h
            if method=='linear' or a in sharp or b in sharp:v=linear_value(ys[k],ys[k+1],t)
            else:v=(2*t**3-3*t*t+1)*ys[k]+(t**3-2*t*t+t)*h*ms[k]+(-2*t**3+3*t*t)*ys[k+1]+(t**3-t*t)*h*ms[k+1]
            if v<min(ys[k:k+2])-1e-10 or v>max(ys[k:k+2])+1e-10:raise LabError('Interpolation overshoot')
            out[i]=v
    return out


def shape_axis(vertices,parameters,anchors,mode,method='cubic',sharp=()):
    if mode not in ('horizontal','vertical'):raise LabError('Unknown axis mode')
    out=[list(point(p)) for p in vertices]
    for axis in ((0,1) if mode=='horizontal' else (2,)):
        values=interpolate(parameters,[p[axis] for p in vertices],anchors,method=method,sharp=sharp)
        for i,v in enumerate(values):out[i][axis]=v
    return [tuple(v) for v in out]


@dataclass(frozen=True)
class Segment:
    kind:str
    length:float=0.
    radius:float=0.
    angle:float=0.
    offset:float=0.
    width:tuple=(6.,6.)
    elevation:tuple=(0.,0.)
    bank:tuple=(0.,0.)
    anchors:tuple=(0.,.25,.5,.75,1.)

    def checked(self):
        if any(not isinstance(v,(list,tuple)) or len(v)!=2 for v in (self.width,self.elevation,self.bank)) or not isinstance(self.anchors,(list,tuple)) or not self.anchors:
            raise LabError('Bounded profile pairs and required stations are mandatory')
        if self.kind not in ('line','arc','s'):raise LabError('Unknown analytic segment')
        finite(self.length,self.radius,self.angle,self.offset,*self.width,*self.elevation,*self.bank,*self.anchors)
        if any(len(x)!=2 for x in (self.width,self.elevation,self.bank)):raise LabError('Profile endpoint pairs required')
        if not all(.1<=x<=30 for x in self.width) or any(abs(x)>.35 for x in self.bank):raise LabError('Profile out of bounds')
        if self.kind=='arc':
            if not 0<abs(self.angle)<=math.pi or not max(self.width)/2+.1<self.radius<=1000:raise LabError('Impossible tight-radius offset')
        elif not .01<=self.length<=1000:raise LabError('Invalid segment length')
        if self.kind=='s' and (abs(self.offset)>self.length/2 or 6*abs(self.offset)/self.length**2*max(self.width)/2>=.8):raise LabError('Excessive S curvature/width')
        if (list(self.anchors)!=sorted(set(self.anchors)) or self.anchors[0]!=0 or self.anchors[-1]!=1 or len(self.anchors)>32):raise LabError('Invalid required stations')
        return self

    def sample(self,u):
        if self.kind=='line':x,y,h=self.length*u,0.,0.
        elif self.kind=='arc':
            theta=abs(self.angle)*u;direction=1 if self.angle>0 else -1
            x,y,h=self.radius*math.sin(theta),direction*self.radius*(1-math.cos(theta)),self.angle*u
        else:
            x,y=self.length*u,self.offset*u*u*(3-2*u)
            h=math.atan2(self.offset*6*u*(1-u),self.length)
        w,z,b=(linear_value(v[0],v[1],u) for v in (self.width,self.elevation,self.bank))
        return (x,y,z),w,h,b

    def length_to(self,u):
        if self.kind=='line':return self.length*u
        if self.kind=='arc':return self.radius*abs(self.angle)*u
        # Deterministic composite Simpson, independent verifier uses denser quadrature.
        n=128;step=u/n
        def f(t):return math.hypot(self.length,6*self.offset*t*(1-t))
        return step/3*(f(0)+f(u)+sum((4 if i%2 else 2)*f(step*i) for i in range(1,n)))


@dataclass(frozen=True)
class Sampling:
    chord:float=.02
    heading:float=.08
    width:float=.15
    elevation:float=.25
    bank:float=.02
    spacing:float=8.
    max_faces:int=256
    max_depth:int=20

    def checked(self):
        finite(self.chord,self.heading,self.width,self.elevation,self.bank,self.spacing)
        if not all(x>0 for x in (self.chord,self.heading,self.width,self.elevation,self.bank,self.spacing)) or self.chord>.025 or self.spacing>8:
            raise LabError('Invalid sampling tolerances')
        if type(self.max_faces)is not int or not 1<=self.max_faces<=256 or type(self.max_depth)is not int or not 1<=self.max_depth<=20:raise LabError('Sampling budget')
        return self


def samples(segment,limits,uniform=None):
    segment.checked();limits.checked()
    def needs(a,b):
        c0,w0,h0,z0=segment.sample(a);c1,w1,h1,z1=segment.sample(b)
        if (segment.length_to(b)-segment.length_to(a)>limits.spacing or abs(h1-h0)>limits.heading
                or abs(w1-w0)>limits.width or abs(c1[2]-c0[2])>limits.elevation or abs(z1-z0)>limits.bank):return True
        ends=[section(c0,w0,h0,z0),section(c1,w1,h1,z1)]
        for fraction in (.25,.5,.75):
            c,w,h,z=segment.sample(a+(b-a)*fraction);pair=section(c,w,h,z)
            for side in (0,1):
                if math.dist(pair[side][:2],[(1-fraction)*ends[0][side][j]+fraction*ends[1][side][j] for j in (0,1)])>limits.chord:return True
        return False
    if uniform is not None:
        finite(uniform)
        if uniform<=0:raise LabError('Invalid uniform spacing')
        count=math.ceil(segment.length_to(1)/uniform)
        if count>4096:raise LabError('Uniform budget')
        # Equal parameter steps give near-uniform chainage for S, use upper speed bound.
        if segment.kind=='s':count=math.ceil(math.hypot(segment.length,1.5*segment.offset)/uniform)
        return sorted(set(segment.anchors)|{i/count for i in range(count+1)})
    out=[0.]
    def divide(a,b,depth):
        if needs(a,b):
            if depth>=limits.max_depth:raise LabError('Sampling recursion exhausted')
            mid=(a+b)/2;divide(a,mid,depth+1);divide(mid,b,depth+1)
        else:
            out.append(b)
            if len(out)-1>limits.max_faces:raise LabError('Sampling face budget exhausted')
    for a,b in zip(segment.anchors,segment.anchors[1:]):divide(a,b,0)
    return out


def strip(segments,limits=Sampling(),origin=(0.,0.),heading=0.,uniform=None):
    if not 1<=len(segments)<=16:raise LabError('Segment budget')
    vertices=[];stations=[];x,y=origin;h=heading;chain=0.
    for k,s in enumerate(segments):
        s.checked()
        if k:
            old=segments[k-1]
            if any(abs(a[-1]-b[0])>1e-10 for a,b in ((old.width,s.width),(old.elevation,s.elevation),(old.bank,s.bank))):raise LabError('Discontinuous section profiles at seam')
        t,_=frame(h)
        for u in samples(s,limits,uniform):
            if k and u==0:continue
            c,w,theta,b=s.sample(u);world=(x+c[0]*t[0]-c[1]*t[1],y+c[0]*t[1]+c[1]*t[0],c[2])
            vertices.extend(section(world,w,h+theta,b));stations.append({'segment':k,'u':u,'chainage':chain+s.length_to(u)})
        c,_,theta,_=s.sample(1);x,y=x+c[0]*t[0]-c[1]*t[1],y+c[0]*t[1]+c[1]*t[0];h+=theta;chain+=s.length_to(1)
        if uniform is None and len(stations)-1>limits.max_faces:raise LabError('Plan sampling budget exhausted')
    faces=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(stations)-1)]
    validate_strip(vertices,faces)
    return vertices,faces,stations


def orient(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def crossing(a,b,c,d):
    eps=1e-9
    def on(p,q,r):return abs(orient(p,q,r))<eps and min(p[0],q[0])-eps<=r[0]<=max(p[0],q[0])+eps and min(p[1],q[1])-eps<=r[1]<=max(p[1],q[1])+eps
    return (orient(a,b,c)*orient(a,b,d)<-eps and orient(c,d,a)*orient(c,d,b)<-eps) or any((on(a,b,c),on(a,b,d),on(c,d,a),on(c,d,b)))


def validate_strip(vertices,faces):
    if len(vertices)<4 or len(vertices)%2 or len(faces)!=len(vertices)//2-1:raise LabError('Invalid paired strip counts')
    v=[point(p) for p in vertices]
    if len(set(v))!=len(v):raise LabError('Duplicate vertices')
    edges=set()
    for i,f in enumerate(faces):
        if tuple(f)!=(2*i,2*i+1,2*i+3,2*i+2):raise LabError('Invalid append topology')
        if orient(v[f[0]],v[f[1]],v[f[2]])<=1e-10 or orient(v[f[0]],v[f[2]],v[f[3]])<=1e-10:raise LabError('Inverted/degenerate quad')
        edges.update(tuple(sorted((a,b))) for a,b in zip(f,(*f[1:],f[0])))
    edges=sorted(edges)
    for i,(a,b) in enumerate(edges):
        for c,d in edges[i+1:]:
            if len({a,b,c,d})==4 and crossing(v[a],v[b],v[c],v[d]):raise LabError('Self-intersecting strip')
    return True
