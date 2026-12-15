"""Independent analytic validator; never imports the construction algorithm."""
import copy,json,math,sys
from bridge.contracts import LabError,finite_tree
from mutation.contracts import revision
from construction.fixtures.oracle import reference,arc_length,HORIZONTAL_CUBIC_AT_5,VERTICAL_CUBIC_AT_5

TOL=3e-5


def xyz(obj):return [v['co'] for v in obj['mesh']['vertices']]
def named(snapshot):return {o['name']:o for o in snapshot['objects']}
def stored(obj):
    out=copy.deepcopy(obj);out.pop('derived',None);return out


def close(a,b,tol=TOL):return len(a)==len(b) and all(abs(x-y)<=tol for x,y in zip(a,b))


def topology_check(obj):
    v=xyz(obj);f=[p['indices'] for p in obj['mesh']['faces']];n=len(v)//2
    errors=[];d=obj['derived'];c=d['topology']['counts']
    expected={'vertices':2*n,'edges':3*n-2,'faces':n-1,'boundary_edges':2*n,'interior_edges':n-2,'components':1,'loose_vertices':0,'loose_edges':0,'nonmanifold_edges':0}
    if len(v)%2 or n<2 or any(c.get(k)!=val for k,val in expected.items()):errors.append('strip_counts')
    if f!=[[2*i,2*i+1,2*i+3,2*i+2] for i in range(n-1)]:errors.append('quad_indices')
    if len(d['triangles'])!=2*(n-1):errors.append('triangle_count')
    for key in ('face_areas','triangle_areas'):
        if not all(a>1e-10 for a in d[key]):errors.append(key)
    for key in ('face_normals','triangle_normals'):
        if not all(a[2]>0 for a in d[key]):errors.append(key)
    for i,p in enumerate(v):
        if any(math.dist(p,q)<1e-7 for q in v[i+1:]):errors.append('duplicate_vertex');break
    edges=[e['indices'] for e in obj['mesh']['edges']]
    def determinant(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    for i,(a,b) in enumerate(edges):
        for c0,d0 in edges[i+1:]:
            if len({a,b,c0,d0})<4:continue
            p,q,r,s=v[a],v[b],v[c0],v[d0]
            if determinant(p,q,r)*determinant(p,q,s)<-1e-12 and determinant(r,s,p)*determinant(r,s,q)<-1e-12:
                errors.append('nonadjacent_edge_crossing')
    return sorted(set(errors))


def created_object_check(obj):
    identity=[[float(i==j) for j in range(4)] for i in range(4)]
    if obj['world_matrix']!=identity or obj['properties']['matrix_basis']!=identity:
        return ['created_object_transform']
    if obj['materials'] or obj['modifiers'] or obj['mesh']['uv']:
        return ['unapproved_created_object_attributes']
    return []


def primitive_expected(name,p):
    # Direct frame equations from independent qualification specification.
    ox,oy,oz=p['origin'];h=p['heading'];w=p['width'];length=p['length']
    t=(math.cos(h),math.sin(h));l=(-t[1],t[0])
    v=[[ox+distance*t[0]+sign*w*l[0]/2,oy+distance*t[1]+sign*w*l[1]/2,oz] for distance in (0,length) for sign in (1,-1)]
    if name=='EdgeAnchored':v[:2]=[[6.,8.,0.],[0.,0.,0.]]
    elif name=='EdgeMidpoint':v[:2]=[[4.5,6.,0.],[-1.5,-2.,0.]]
    elif name=='WidthLock':v[:2]=[[0.,4.,.3],[0.,-4.,-.3]]
    elif name=='WidthBank':v[:2]=[[0.,4.,.4],[0.,-4.,-.4]]
    elif name=='WidthAnchor':v[:2]=[[0.,3.,.3],[0.,-5.,-.3]]
    if name.startswith('Bank'):
        dz={'BankPositive':.3,'BankNegative':-.3,'BankZero':0.}[name]
        for i in range(len(v)):v[i][2]=2+ (dz if i%2==0 else -dz)
    if name=='Extension':
        v += [[9.,3.,.5],[9.,-3.,.5],[13-6/math.sqrt(20),2+12/math.sqrt(20),1.],[13+6/math.sqrt(20),2-12/math.sqrt(20),1.]]
    return v


def assembled(plan):
    x,y=plan['origin'];heading=plan['heading'];distance=0.;out=[]
    for s in plan['segments']:
        out.append((s,x,y,heading,distance))
        a,b,h=reference(s['kind'],s['length'],s['radius'],s['angle'],s['offset'],1.)
        x,y=x+a*math.cos(heading)-b*math.sin(heading),y+a*math.sin(heading)+b*math.cos(heading)
        heading+=h;distance+=arc_length(s['kind'],s['length'],s['radius'],s['angle'],s['offset'])
    return out,distance


def oracle_point(part,u):
    s,x,y,heading,chain=part
    a,b,theta=reference(s['kind'],s['length'],s['radius'],s['angle'],s['offset'],u)
    cx=x+a*math.cos(heading)-b*math.sin(heading);cy=y+a*math.sin(heading)+b*math.cos(heading)
    w=s['width'][0]+u*(s['width'][1]-s['width'][0]);z=s['elevation'][0]+u*(s['elevation'][1]-s['elevation'][0]);bank=s['bank'][0]+u*(s['bank'][1]-s['bank'][0]);h=heading+theta
    return [[cx-sign*w*math.sin(h)/2,cy+sign*w*math.cos(h)/2,z+sign*w*math.tan(bank)/2] for sign in (1,-1)],w,z,bank,h


def locate(center,parts):
    choices=[]
    for i,part in enumerate(parts):
        s,x,y,h,c=part;dx,dy=center[0]-x,center[1]-y
        a=dx*math.cos(h)+dy*math.sin(h);b=-dx*math.sin(h)+dy*math.cos(h)
        if s['kind']=='arc':
            sign=1 if s['angle']>0 else -1
            u=math.atan2(a,s['radius']-sign*b)/abs(s['angle'])
        else:u=a/s['length']
        if -1e-6<=u<=1+1e-6:
            u=max(0.,min(1.,u));pair,*_=oracle_point(part,u)
            error=math.dist(center[:2],[(pair[0][j]+pair[1][j])/2 for j in (0,1)])
            choices.append((error,i,u))
    if not choices:raise LabError('Station outside analytic reference')
    return min(choices)


def metrics_for_pairs(pairs,locations,parts):
    chord=elevation=bank_error=heading_step=width_step=bank_step=height_step=spacing=0.
    for i in range(len(pairs)-1):
        _,a,ua=locations[i];_,b,ub=locations[i+1]
        if a!=b:
            if abs(ua-1)>1e-5 or b!=a+1:raise LabError('Interval skips an analytic join')
            a=b;ua=0.
        part=parts[a];s=part[0]
        p0,w0,z0,b0,h0=oracle_point(part,ua);p1,w1,z1,b1,h1=oracle_point(part,ub)
        heading_step=max(heading_step,abs(h1-h0));width_step=max(width_step,abs(w1-w0));bank_step=max(bank_step,abs(b1-b0));height_step=max(height_step,abs(z1-z0))
        spacing=max(spacing,arc_length(s['kind'],s['length'],s['radius'],s['angle'],s['offset'],ub)-arc_length(s['kind'],s['length'],s['radius'],s['angle'],s['offset'],ua))
        for j in range(33):
            f=j/32;u=ua+(ub-ua)*f;expected,w,z,bk,h=oracle_point(part,u)
            interpolated=[[pairs[i][side][axis]*(1-f)+pairs[i+1][side][axis]*f for axis in range(3)] for side in (0,1)]
            for side in (0,1):chord=max(chord,math.dist(expected[side][:2],interpolated[side][:2]))
            elevation=max(elevation,abs(sum(p[2] for p in interpolated)/2-z))
            hw=math.dist(interpolated[0][:2],interpolated[1][:2]);measured=math.atan2(interpolated[0][2]-interpolated[1][2],hw)
            bank_error=max(bank_error,abs(measured-bk))
    return {'max_chord_error_m':chord,'max_interpolated_elevation_error_m':elevation,'max_interpolated_bank_error_rad':bank_error,
            'max_heading_step_rad':heading_step,'max_width_step_m':width_step,'max_bank_step_rad':bank_step,'max_elevation_step_m':height_step,'max_plan_spacing_m':spacing}


def shape_metrics(obj,plan):
    v=xyz(obj);parts,length=assembled(plan);protected=plan['append_existing']
    pairs=[v[i:i+2] for i in range(2 if protected else 0,len(v),2)]
    locations=[];errors=[];coord=width_error=z_error=bank_error=0.
    for pair in pairs:
        center=[(pair[0][j]+pair[1][j])/2 for j in range(3)];loc=locate(center,parts);locations.append(loc)
        _,i,u=loc;expected,w,z,bank,h=oracle_point(parts[i],u)
        coord=max(coord,*(math.dist(a,b) for a,b in zip(expected,pair)))
        width_error=max(width_error,abs(math.dist(pair[0][:2],pair[1][:2])-w));z_error=max(z_error,abs(center[2]-z))
        bank_error=max(bank_error,abs(math.atan2(pair[0][2]-pair[1][2],math.dist(pair[0][:2],pair[1][:2]))-bank))
    # Resolve equivalent endpoints to previous segment so the next interval never skips a seam.
    for j in range(1,len(locations)):
        err,i,u=locations[j]
        if i and u<1e-6:locations[j]=(err,i-1,1.)
    for a,b in zip(locations,locations[1:]):
        if (b[1],b[2])<=(a[1],a[2]):raise LabError('Reversed/coincident reference stations')
    anchor=0.
    for part in parts:
        for u in part[0]['anchors']:
            expected,*_=oracle_point(part,u)
            anchor=max(anchor,min(max(math.dist(a,b) for a,b in zip(expected,pair)) for pair in pairs))
    m=metrics_for_pairs(pairs,locations,parts)
    if max(coord,width_error,z_error,anchor)>TOL or bank_error>1e-5:errors.append('analytic_station_or_anchor')
    limits=plan['sampling']
    for key,limit in [('max_chord_error_m',.025),('max_heading_step_rad',limits['heading']+1e-6),('max_width_step_m',limits['width']+1e-5),('max_bank_step_rad',limits['bank']+1e-6),('max_elevation_step_m',limits['elevation']+1e-5),('max_plan_spacing_m',limits['spacing']+1e-5)]:
        if m[key]>limit:errors.append(key)
    if m['max_interpolated_bank_error_rad']>.001:errors.append('interpolated_bank_deviation')
    # Independent uniform baseline: explicit reference evaluations, not the adaptive library.
    uniform=[];uloc=[]
    for i,part in enumerate(parts):
        s=part[0];length_upper=math.hypot(s['length'],1.5*s['offset']) if s['kind']=='s' else arc_length(s['kind'],s['length'],s['radius'],s['angle'],s['offset'])
        n=math.ceil(length_upper/plan['uniform_spacing']);us=sorted(set(s['anchors'])|{j/n for j in range(n+1)})
        for u in us:
            if i and u==0:continue
            uniform.append(oracle_point(part,u)[0]);uloc.append((0.,i,u))
    um=metrics_for_pairs(uniform,uloc,parts)
    m.update(length_m=length+(4 if protected else 0),stations=len(v)//2,vertices=len(v),edges=len(obj['mesh']['edges']),quads=len(obj['mesh']['faces']),triangles=len(obj['derived']['triangles']),
             max_vertex_error_m=coord,max_width_error_m=width_error,max_elevation_error_m=z_error,max_bank_error_rad=bank_error,max_anchor_error_m=anchor,
             uniform_quads=len(uniform)-1+(1 if protected else 0),uniform_max_chord_error_m=um['max_chord_error_m'],uniform_max_bank_error_rad=um['max_interpolated_bank_error_rad'],
             faces_per_meter=len(obj['mesh']['faces'])/(length+(4 if protected else 0)),reference_samples_per_interval=33,connection_integrity=True)
    if m['quads']>256 or um['max_chord_error_m']>.025:errors.append('sampling_budget_or_uniform_accuracy')
    return m,errors


def protected_diff(before,after,request):
    b=named(before);a=named(after);scope=request.scope;errors=[]
    expected=set(b)|set(scope['create_objects'])
    if set(a)!=expected:return ['unexpected_object_inventory']
    for name in b:
        if name not in scope['edit_objects']:
            if stored(b[name])!=stored(a[name]):errors.append('protected_object:'+name)
            continue
        original=stored(b[name]);actual=stored(a[name])
        if request.plan_id=='interpolation':
            mode=request.parameters['targets'][name]['mode'];axes=(0,1) if mode=='horizontal' else (2,)
            for index in (4,5):
                for axis in axes:actual['mesh']['vertices'][index]['co'][axis]=original['mesh']['vertices'][index]['co'][axis]
            # Bounds-derived dimensions may change after the specifically authorized edit.
            actual['properties']['dimensions']=original['properties']['dimensions']
            if actual!=original:errors.append('locked_axes_or_anchor:'+name)
        else:
            for k in ('name','custom','world_matrix','collections','materials','modifiers'):
                if actual[k]!=original[k]:errors.append('protected_metadata:'+k)
            props=copy.deepcopy(actual['properties']);props['dimensions']=original['properties']['dimensions']
            if props!=original['properties']:errors.append('protected_transform_properties')
            bm,am=original['mesh'],actual['mesh']
            if am['vertices'][:4]!=bm['vertices'] or am['faces'][:1]!=bm['faces']:errors.append('protected_seam')
            for k in ('name','properties','custom','uv'):
                value=copy.deepcopy(am[k])
                if k=='properties' and bm[k].get('use_auto_texspace') and value.get('use_auto_texspace'):
                    # Auto texture-space bounds are geometry-derived; source has no material/UV.
                    for field in ('texspace_location','texspace_size'):value[field]=bm[k][field]
                if value!=bm[k]:errors.append('protected_mesh_metadata:'+k)
            oldedges={tuple(sorted(e['indices'])):e['properties'] for e in bm['edges']}
            newedges={tuple(sorted(e['indices'])):e['properties'] for e in am['edges']}
            if any(newedges.get(k)!=value for k,value in oldedges.items()):errors.append('protected_edge_attributes')
            if any(x['name'] not in ('.edge_verts','.corner_vert','.corner_edge','.select_vert','.select_edge','.select_poly','sharp_face') for x in bm['attributes']+am['attributes']):errors.append('unmodeled_append_attribute')
    if before['materials']!=after['materials'] or before['collections']!=after['collections']:errors.append('protected_material_collection')
    bs=copy.deepcopy(before['scenes']);ats=copy.deepcopy(after['scenes'])
    for scene in ats:scene['objects']=[n for n in scene['objects'] if n not in scope['create_objects']]
    if bs!=ats:errors.append('protected_scene_units_organization')
    return errors


def validate(before,after,request=None):
    finite_tree(after);finite_tree(before)
    if request is None:
        errors=[] if before==after else ['recovery_semantic_mismatch']
        return {'status':'failed' if errors else 'passed','errors':errors,'before_revision':revision(before),'after_revision':revision(after),'metrics':{}}
    request.checked();errors=protected_diff(before,after,request);metrics={};a=named(after)
    try:
        for name in request.scope['create_objects']:errors.extend(created_object_check(a[name]))
        if request.plan_id=='primitives':
            for name,p in request.parameters['primitive_objects'].items():
                props = a[name]['properties']
                if (props.get('hide_render') is not False or props.get('hide_viewport') is not False
                        or props.get('visible_camera') is not True):
                    errors.append('primitive_visibility:'+name)
                expected=primitive_expected(name,p);actual=xyz(a[name]);err=max((math.dist(x,y) for x,y in zip(expected,actual)),default=1.)
                if len(actual)!=len(expected) or err>1e-5:errors.append('primitive_coordinates:'+name)
                errors.extend(name+':'+e for e in topology_check(a[name]));metrics[name]={'max_coordinate_error_m':err,'vertices':len(actual),'quads':len(a[name]['mesh']['faces'])}
        elif request.plan_id=='interpolation':
            for name in request.parameters['targets']:
                target={'Interpolation_H':HORIZONTAL_CUBIC_AT_5,'Interpolation_L':12/7,'Interpolation_V':VERTICAL_CUBIC_AT_5,'Interpolation_Sharp':10/7}[name]
                v=xyz(a[name]);axis=1 if name in ('Interpolation_H','Interpolation_L') else 2
                measured=(v[4][axis]+v[5][axis])/2
                if abs(measured-target)>1e-5:errors.append('independent_interpolation:'+name)
                errors.extend(name+':'+e for e in topology_check(a[name]));metrics[name]={'expected':target,'measured':measured,'locked_axes_and_anchors_checked':True}
        else:
            obj=a[request.parameters['target']];errors.extend(topology_check(obj));metrics,shape_errors=shape_metrics(obj,request.parameters);errors.extend(shape_errors)
    except (KeyError,IndexError,TypeError,ValueError) as exc:raise LabError('Malformed construction result') from exc
    return {'status':'failed' if errors else 'passed','errors':sorted(set(errors)),'before_revision':revision(before),'after_revision':revision(after),'metrics':metrics}


def _require_fields(actual, expected):
    # Compare just the contract fields. In particular, False cannot stand in for 0.
    for name, value in expected.items():
        if revision(actual[name]) != revision(value):
            raise LabError("Unexpected sentinel property: "+name)


def _appearance(snapshot, obj, windows):
    _require_fields(obj['properties'], dict(hide_render=False, hide_viewport=False,
        visible_camera=True, visible_diffuse=True, visible_glossy=True, visible_shadow=True,
        visible_transmission=True, visible_volume_scatter=True))
    mat, = (m for m in snapshot['materials'] if m['name']=='Sentinel_Material')
    # RNA float32 values of the fixed synthetic 0.8 grey and 0.4 roughness.
    grey = [0.800000011920929]*3+[1.0]
    _require_fields(mat['properties'], dict(diffuse_color=grey, metallic=0.0,
        roughness=0.4000000059604645, specular_intensity=0.5, specular_color=[1.,1.,1.],
        use_backface_culling=False, use_nodes=windows))
    if mat['custom']!={}:
        raise LabError('Unexpected sentinel material attributes')
    graph = mat['nodes']
    if not windows:
        if graph is not None:
            raise LabError('Unexpected Cloud material graph')
        return
    nodes = {n['type']:n for n in graph['nodes']}
    if (len(graph['nodes'])!=2 or len(nodes)!=2
            or graph['links']!=[['Principled BSDF','BSDF','Material Output','Surface']]):
        raise LabError('Unexpected sentinel graph')
    shader = nodes['ShaderNodeBsdfPrincipled']
    output = nodes['ShaderNodeOutputMaterial']
    if shader['name']!='Principled BSDF' or output['name']!='Material Output':
        raise LabError('Unexpected sentinel node identity')
    _require_fields(output['properties'], dict(mute=False, is_active_output=True, target='ALL'))
    _require_fields(shader['properties'], dict(mute=False))
    sockets = {s['name']:s.get('default_value') for s in shader['inputs']}
    if len(sockets)!=len(shader['inputs']):
        raise LabError('Ambiguous sentinel shader input')
    _require_fields(sockets, {'Base Color':grey, 'Metallic':0., 'Roughness':.5, 'Alpha':1.,
        'IOR':1.5, 'Specular IOR Level':.5, 'Emission Strength':0., 'Normal':[0.,0.,0.],
        'Transmission Weight':0., 'Coat Weight':0., 'Sheen Weight':0., 'Subsurface Weight':0.})


def qualify_sentinel(snapshot, *, subdivision):
    """Bind the initial protected quad before any self-comparison or registration."""
    def vector(actual, expected):
        return (type(actual) is list and len(actual)==len(expected)
                and all(type(a) in (int,float) and a==b for a,b in zip(actual,expected)))

    try:
        obj, = (o for o in snapshot['objects'] if o['name']=='Protected_Sentinel')
        scene, = snapshot['scenes']
        mesh = obj['mesh']
        face, = mesh['faces']
        uv, = mesh['uv']
        points = [[0,0,0],[2,0,0],[2,2,0],[0,2,0]]
        world = [[1,0,0,300],[0,1,0,300],[0,0,1,5],[0,0,0,1]]
        corners = [[0,0],[1,0],[1,1],[0,1]]
        edges = [e['indices'] for e in mesh['edges']]
        if (type(scene['objects']) is not list or scene['objects'].count(obj['name'])!=1
                or mesh['name']!='Protected_Sentinel_Mesh'
                or obj['custom']!={'rtp_protected':'ENG005 synthetic sentinel'}
                or not vector(obj['properties']['location'],[300,300,5])
                or not all(vector(a,b) for a,b in zip(obj['world_matrix'],world,strict=True))
                or not all(vector(a,b) for a,b in zip(xyz(obj),points,strict=True))
                or any(type(i) is not int for e in edges for i in e)
                or sorted(sorted(e) for e in edges)!=[[0,1],[0,3],[1,2],[2,3]]
                or face['indices']!=[0,1,2,3] or any(type(i) is not int for i in face['indices'])
                or type(face['properties']['material_index']) is not int or face['properties']['material_index']!=0
                or obj['materials']!=['Sentinel_Material']
                or [m['name'] for m in snapshot['materials']].count('Sentinel_Material')!=1
                or uv['name']!='Sentinel_UV'
                or not all(vector(a,b) for a,b in zip(uv['values'],corners,strict=True))):
            raise LabError('Unexpected visual sentinel')
        windows = sys.platform=='win32'
        if not windows and not sys.platform.startswith('linux'):
            raise LabError('Unreviewed visual fixture platform')
        _appearance(snapshot, obj, windows)
        if subdivision:
            mod, = obj['modifiers']
            if (mod['name']!='Sentinel_Subdivision' or mod['type']!='SUBSURF'
                    or type(mod['properties']['levels']) is not int or mod['properties']['levels']!=1
                    or mod['properties']['show_viewport'] is not False):
                raise LabError('Unexpected sentinel subdivision')
            _require_fields(mod['properties'], dict(show_render=True, render_levels=2,
                subdivision_type='CATMULL_CLARK', boundary_smooth='ALL', uv_smooth='PRESERVE_BOUNDARIES',
                quality=3, use_creases=True, use_custom_normals=False, use_limit_surface=True))
            if windows:
                _require_fields(mod['properties'], dict(use_adaptive_subdivision=False))
        elif obj['modifiers']!=[]:
            raise LabError('Unexpected sentinel modifier')
    except LabError:
        raise
    except (KeyError,TypeError,ValueError,IndexError,AttributeError) as exc:
        raise LabError('Malformed visual sentinel') from exc


def qualify_interpolation(objects):
    for name in ('Interpolation_H','Interpolation_V','Interpolation_L','Interpolation_Sharp'):
        horizontal=name in ('Interpolation_H','Interpolation_L')
        ys=[0,3,0,0] if horizontal else [0,0,0,0]
        zs=[0,.2,.7,1] if horizontal else [0,1,.7,2]
        expected_points=[[x,y+sign*.5,z] for x,y,z in zip([0,2,5,9],ys,zs) for sign in (1,-1)]
        points = xyz(objects[name])
        if len(points) != len(expected_points) or any(
                not close(a,b,1e-5) for a,b in zip(points,expected_points)):
            raise LabError('Interpolation source anchor mismatch')


def qualify_source(snapshot):
    qualify_sentinel(snapshot, subdivision=True)
    objects=named(snapshot)
    expected={'Protected_Road','Protected_Sentinel','Interpolation_H','Interpolation_V','Interpolation_L','Interpolation_Sharp'}
    if set(objects)!=expected:raise LabError('Unknown construction source inventory')
    if xyz(objects['Protected_Road'])!=[[-4.,3.,0.],[-4.,-3.,0.],[0.,3.,0.],[0.,-3.,0.]]:raise LabError('Protected seam source mismatch')
    for name in expected-{'Protected_Sentinel'}:
        if topology_check(objects[name]):raise LabError('Invalid source strip')
    qualify_interpolation(objects)
    if xyz(objects['Protected_Sentinel'])!=[[0.,0.,0.],[2.,0.,0.],[2.,2.,0.],[0.,2.,0.]]:raise LabError('Sentinel source mismatch')
    for s in snapshot['scenes']:
        if s['units']['system']!='METRIC' or s['units']['scale_length']!=1. or s['units']['length_unit']!='METERS':raise LabError('Source units')
    return validate(snapshot,snapshot)
