"""Independent visual, UV, shared-data and derivative checks."""
import copy,json,math
from bridge.contracts import finite_tree,LabError
from mutation.contracts import revision
from boundary.validation import analyze
from boundary.plans import catalogue
from products.plans import VIS,PHY,MATS,PROFILES,current
from products.surface import require,compare,grid,triangles,stats,center


def geo(m):
    return revision({x:m[x] for x in ('v','f')})


def inventory(s,names):
    require(set(s['roads'])==set(names) and len(s['scenes'])==1,'inventory')
    require(s['scenes'][0]['units']['system']=='METRIC' and s['scenes'][0]['units']['scale_length']==1,'units')
    require(len({m['mesh'] for m in s['roads'].values()})==len(names),'alias')
    for m in s['roads'].values():
        require(m['world']==[[int(i==j) for j in range(4)] for i in range(4)],'transform')


def qualify_source(s):
    inventory(s,VIS)
    require({o['name'] for o in s['objects']}=={'Protected_Sentinel','Shared'},'guard inventory')
    grade=[[x,y,z] for x,z in [(0,0),(4,0),(9,.5)] for y in (3,-3)]
    expected=[[[x,y,0] for x in (0,4,8) for y in (3,-3)],
              [[x,y,2] for y in (20,23,26) for x in (8,12)],None,grade,grade[:4],grade[2:]]
    for i,name in enumerate(VIS):
        m=s['roads'][name]
        v=m['v']
        n=[2,2,25,2,1,1][i]
        require(not m['slots'] and not m['uv'] and m['f']==[[j,j+1,j+3,j+2] for j in range(0,2*n,2)],'source strip')
        grid(m,n,1,v)
        list(triangles(m))
        if i==2:
            ledger=json.loads(m['custom']['survey'])
            require(ledger['candidate_status']=='derived_complete' and not ledger['gap'],'provisional')
            ss=[r['parameter'] for r in ledger['stations']]
            plan=catalogue()['irregular_s']
            require(len(ss)==26 and all(b>a for a,b in zip(ss,ss[1:])) and
                    all(o['station'] in ss for o in plan['evidence']['observations']),'survey controls')
            metrics,errors=analyze(ss,[v[j:j+2] for j in range(0,len(v),2)],plan)
            require(not errors,'survey mismatch')
        else:require(all(math.dist(a,b)<1e-5 for a,b in zip(v,expected[i])),'source oracle')
    return validate(s,s)


def uv_check(m,i,shift=0):
    ids=[[0,0],[1,1],[0]*8+[1]*8+[2]*9,[0,1],[0],[1]][i]
    slots=list(dict.fromkeys(ids))
    require(m['slots']==[MATS[x] for x in slots] and m['indices']==[slots.index(x) for x in ids],'material assignment')
    require(set(m['uv'])=={'RoadUV'},'layer')
    uv=m['uv']['RoadUV']
    require(len(uv)==4*len(ids),'loop count')
    residual=[];stretch=[];seams=[]
    for j,mat in enumerate(ids):
        if not j or mat!=ids[j-1]:
            start=shift
            if j:seams.append(j)
        pts=[m['v'][k] for k in m['f'][j]]
        end=start+math.dist(center(pts[:2]),center(pts[2:]))/[4,2,3][mat]
        u,w=[math.dist(a[:2],b[:2])*.5 if mat==1 else 1 for a,b in (pts[:2],pts[2:])]
        expected=[[0,start],[u,start],[w,end],[0,end]]
        if i<2:
            span,step=[(1,1),(2,1.5)][i]
            expected=[[0,j*step+shift],[span,j*step+shift],[span,(j+1)*step+shift],[0,(j+1)*step+shift]]
        face=uv[j*4:j*4+4]
        residual.extend(math.dist(a,b) for a,b in zip(face,expected))
        require(max(residual)<1e-5,'UV mirror, discontinuity or scale')
        for h in range(4):
            stretch.append(math.dist(pts[h],pts[h-1])/math.dist(face[h],face[h-1]))
        start=end
    return dict(max_loop_error=max(residual),meters_per_uv=stats(stretch),seams=seams,slots=m['slots'],indices=m['indices'],loops=uv)


def verify(before,after,req):
    inventory(after,VIS+PHY)
    old=before['roads'];new=after['roads']
    key=req.plan_id
    require(new[VIS[3]]['v'][2:4]==new[VIS[4]]['v'][-2:]==new[VIS[5]]['v'][:2],'visual seam')
    require(before['objects']==after['objects'] and before['collections']==after['collections'],'protected sentinel')
    scene=copy.deepcopy(after['scenes'])
    if key in PROFILES:scene[0]['objects']=[o for o in scene[0]['objects'] if o not in PHY]
    require(scene==before['scenes'],'scene changed')
    require(all(after['material_users'].get(k)==v for k,v in before['material_users'].items()),
            'material dependencies')
    materials={m['name']:m for m in after['materials']}
    original={m['name']:m for m in before['materials']}
    require(set(materials)==set(original)|set(MATS) and all(materials[k]==v for k,v in original.items())
            and all(materials[k]['nodes'] is None for k in MATS),'shared material')
    metrics={};grids=[]
    for i,(name,pname) in enumerate(zip(VIS,PHY)):
        vis,phy=new[name],new[pname]
        expected=copy.deepcopy(old[name])
        if key=='stale' and i==0:
            for v in expected['v'][-2:]:v[2]+=.125
        for field in ('v','edges','f','mesh','groups','custom'):
            require(vis[field]==expected[field],'protected visual '+field)
        require(phy['slots']==[MATS[3]] and not any(phy['indices']) and not phy['uv'],'physics material or UV')
        if key in PROFILES:
            require(vis['triangles']==old[name]['triangles'],'visual triangulation')
        if key not in PROFILES:
            if key=='appearance' and i==0:
                for loop in expected['uv']['RoadUV']:loop[1]+=1
            require(vis==expected,'unexpected visual revision')
        uv=uv_check(vis,i,int(key=='appearance' and i==0))
        ledger=json.loads(phy['custom']['ledger'])
        unchanged=key not in PROFILES and (key!='rebuild' or i!=0)
        if unchanged:require(phy==old[pname],'unauthorized derivative edit')
        else:
            require(ledger['source']==req.source_sha256 and ledger['approval']==req.approval_id and ledger['recipe']==key,'wrong source')
            require(ledger['uv']==revision(vis['uv']['RoadUV']) and ledger['material']==revision(vis['indices']),'appearance hash')
        require(ledger['visual']==name and ledger['physics']==pname and ledger['physics_geometry']==geo(phy)
                and ledger['export'] is False and ledger['tool']=='0.2.2','dependency')
        require(ledger['version']==1 and ledger['evidence']=='derived_complete' and
                ledger['intent']==['visible_visual_only','invisible_collision_only'],'ledger metadata')
        stale=not current(ledger,geo(vis))
        require(stale==(key=='stale' and i==0),'stale gate')
        source=old[name] if stale else vis
        pre=ledger['pre_subdivision']
        require(pre['f']==source['f'] and len(pre['v'])==len(source['v']) and
                all(x==a and y==b and abs(z-c+.001)<1e-6 for (x,y,z),(a,b,c) in zip(pre['v'],source['v'])),'offset')
        k=2**req.parameters['level']
        if k==1:require(phy['v']==pre['v'] and phy['f']==pre['f'],'control mismatch')
        report,rows=compare(source,phy,k)
        if stale:report['eligible']=False
        if req.parameters['level']==0:require(report['vertical']['max']<1e-6,'wrong control surface')
        grids.append(rows)
        metrics[name]=dict(uv=uv,ledger=ledger,stale=stale,surface=report)
    joined,left,right=grids[3][k],grids[4][-1],grids[5][0]
    delta=lambda a,b:max(math.dist(x,y) for x,y in zip(a,b))
    metrics['seam']=dict(separate=delta(left,right),joined=max(delta(left,joined),delta(right,joined)))
    if max(metrics['seam'].values())>1e-5:
        for name in VIS[3:]:metrics[name]['surface']['eligible']=False
    return metrics


def validate(before,after,request=None):
    finite_tree(after)
    errors=[];metrics={}
    try:
        if request is None:require(before==after,'recovery mismatch')
        else:metrics=verify(before,after,request)
    except (ValueError,KeyError,IndexError,TypeError,ZeroDivisionError) as exc:errors.append(str(exc))
    return dict(status='failed' if errors else 'passed',errors=errors,metrics=metrics,
                before_revision=revision(before),after_revision=revision(after))
