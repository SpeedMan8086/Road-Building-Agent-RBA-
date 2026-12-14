"""Independent measurements on stored Blender triangles and topological grids."""
import math
from collections import Counter,deque
from bridge.contracts import LabError


def require(ok,message):
    if not ok:raise LabError(message)


def stats(xs):
    return dict(max=max(map(abs,xs),default=None),mean=sum(map(abs,xs))/len(xs) if xs else None,
                rmse=math.sqrt(sum(x*x for x in xs)/len(xs)) if xs else None,
                low=min(xs,default=None),high=max(xs,default=None))


def center(points):
    return [sum(axis)/len(points) for axis in zip(*points)]


def grid(mesh,n,k,base):
    v,f,edges,tris=[mesh[key] for key in ('v','f','edges','triangles')]
    end=n*k
    require((len(v),len(edges),len(f),len(tris))==((end+1)*(k+1),2*end*k+end+k,end*k,2*end*k),'counts')
    require(len(set(map(tuple,v)))==len(v),'duplicates')
    graph=[set() for _ in v]
    for a,b in edges:
        graph[a].add(b)
        graph[b].add(a)
    def distances(p):
        start=min(range(len(v)),key=lambda i:math.dist(p,v[i]))
        d={start:0}
        queue=deque([start])
        while queue:
            a=queue.popleft()
            for b in graph[a]-d.keys():
                queue.append(b)
                d[b]=d[a]+1
        require(len(d)==len(v),'disconnected')
        return d
    a,b=map(distances,base[:2])
    addr=[((a[i]+b[i]-k)//2,(a[i]-b[i]+k)//2) for i in range(len(v))]
    lookup=dict(zip(addr,v))
    require(set(lookup)=={(i,j) for i in range(end+1) for j in range(k+1)},'grid coverage')
    cells=Counter(frozenset(addr[i] for i in face) for face in f)
    require(all(cells[frozenset(((i,j),(i+1,j),(i,j+1),(i+1,j+1)))]==1
                for i in range(end) for j in range(k)),'invalid grid cells')
    require(all(math.dist(addr[a],addr[b])==1 for a,b in edges),'edge incidence')
    incidence=Counter(tuple(sorted((a,b))) for face in f for a,b in zip(face,face[1:]+face[:1]))
    require(set(incidence)=={tuple(sorted(e)) for e in edges} and
            all(v in (1,2) for v in incidence.values()) and
            list(incidence.values()).count(1)==2*(end+k),'nonmanifold or loose')
    return [[lookup[i,j] for j in range(k+1)] for i in range(end+1)]


def triangles(mesh):
    for face in mesh['triangles']:
        a,b,c=[mesh['v'][i] for i in face]
        u,v,w=[x-y for x,y in zip(b,a)]
        r,s,t=[x-y for x,y in zip(c,a)]
        normal=(v*t-w*s,w*r-u*t,u*s-v*r)
        require(normal[2]>1e-10,'inverted/degenerate triangle')
        yield a,b,c,normal


def probe(points,target,edge_matches=None):
    hits=[]
    missing=ambiguous=0
    for x,y,z in points:
        heights=[]
        for a,b,c,normal in target:
            dx,dy=x-a[0],y-a[1]
            u=(dx*(c[1]-a[1])-dy*(c[0]-a[0]))/normal[2]
            if u< -1e-6 or u>1.000001:continue
            v=((b[0]-a[0])*dy-(b[1]-a[1])*dx)/normal[2]
            if v>=-1e-6 and u+v<=1.000001:
                heights.append(a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]))
        if not heights and edge_matches is not None:
            # Use the precommitted metric XY bound at a finite mesh edge.
            best=math.inf
            for a,b,c,_ in target:
                for l,r in ((a,b),(b,c),(c,a)):
                    dx,dy=r[0]-l[0],r[1]-l[1]
                    t=max(0,min(1,((x-l[0])*dx+(y-l[1])*dy)/(dx*dx+dy*dy)))
                    gap=math.hypot(l[0]+t*dx-x,l[1]+t*dy-y)
                    if gap<best:
                        best=gap
                        height=l[2]+t*(r[2]-l[2])
            if best<=1e-5:
                heights.append(height)
                edge_matches.append(best)
        if not heights:missing+=1
        elif max(heights)-min(heights)>1e-5:ambiguous+=1
        else:hits.append(z-max(heights))
    return hits,missing,ambiguous


def compare(visual,physics,k):
    base=[[x,y,z-.001] for x,y,z in visual['v']]
    ref=list(triangles(dict(visual,v=base)))
    actual=list(triangles(physics))
    n=len(visual['f'])
    rows=grid(physics,n,k,base)
    points=physics['v']+[center(t[:3]) for t in actual]
    edge_matches=[]
    dz,miss,amb=probe(points,ref,edge_matches)
    reverse,m,a=probe([center(t[:3]) for t in ref],actual,edge_matches)
    dz.extend(-x for x in reverse)
    anchor=[]
    boundary=[];xy=[];width=[];bank=[];height=[];profile=[]
    for i,row in enumerate(rows):
        j=min(n-1,i//k)
        fraction=i/k-j
        expected=[[x+(y-x)*fraction for x,y in zip(base[2*j+h],base[2*j+2+h])] for h in (0,1)]
        pair=[row[0],row[-1]]
        for p,q in zip(pair,expected):
            boundary.append(math.dist(p,q))
            xy.append(math.dist(p[:2],q[:2]))
            if i%k==0:anchor.append(math.dist(p,q))
        def section(l,r):
            w=math.dist(l[:2],r[:2])
            return w,math.atan2(l[2]-r[2],w),(l[2]+r[2])/2
        dw,db,dh=[x-y for x,y in zip(section(*pair),section(*expected))]
        width.append(dw);bank.append(db);height.append(dh)
        profile.append([i/k,dw,db,dh])
    result=dict(counts=[len(physics[x]) for x in ('v','edges','f','triangles')],
                edge_matches=len(edge_matches),max_edge_gap=max(edge_matches,default=0),sampled=len(points)+len(ref),matched=len(dz),missing=miss+m,ambiguous=amb+a,
                vertical=stats(dz),crossings=sum(x>.001 for x in dz),
                min_normal_z=min(t[3][2]/math.hypot(*t[3]) for t in actual),
                min_triangle_area=min(math.hypot(*t[3])/2 for t in actual),
                density=len(physics['f'])/n,sections=profile)
    for key,values in zip(('anchor','boundary','xy','width','bank','elevation'),(anchor,boundary,xy,width,bank,height)):
        result[key]=stats(values)
    result['eligible']=bool(dz and not (miss+m+amb+a) and result['vertical']['max']<=.0001 and
        all(result[x]['max']<=1e-5 for x in ('anchor','boundary','xy','width','bank','elevation')))
    return result,rows
