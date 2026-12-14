"""Fixed product worker. All visual geometry uses identity world transforms."""
import json,math,time,resource
import bpy
import bmesh
from bridge.contracts import LabError
from mutation.contracts import revision
from products.blender.snapshot import geometry
from products.plans import VIS,PHY,MATS,REGIONS,budget,PROFILES


def directional(v,regions):
    rows=[]
    start=0
    for i,mat in enumerate(regions):
        if i and mat!=regions[i-1]:start=0
        a,b,c,d=v[2*i:2*i+4]
        mid=lambda x,y: [(p+q)*.5 for p,q in zip(x,y)]
        span=lambda x,y: math.dist(x[:2],y[:2])/2 if mat==1 else 1
        end=start+math.dist(mid(a,b),mid(c,d))/(4,2,3)[mat]
        rows.extend([(0,start),(span(a,b),start),(span(c,d),end),(0,end)])
        start=end
    return rows


def active(o):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=o
    o.select_set(True)


def dress(o,i):
    m=o.data
    if m.materials or m.uv_layers:raise LabError('Attributed visual denied')
    regions=REGIONS[i]
    slots=sorted(set(regions))
    for mat in slots:m.materials.append(bpy.data.materials[MATS[mat]])
    for face,mat in zip(m.polygons,regions):face.material_index=slots.index(mat)
    coords=directional(geometry(m)['v'],regions)
    uv=m.uv_layers.new(name='RoadUV')
    if i<3:
        active(o)
        for j,x in enumerate(uv.data):
            x.uv=coords[j] if j<4 else (0,0)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bm=bmesh.from_edit_mesh(m)
        bm.faces.ensure_lookup_table()
        bm.faces.active=bm.faces[0]
        layer=bm.loops.layers.uv.verify()
        for face in bm.faces:
            for loop in face.loops:
                loop[layer].select=True
                loop[layer].select_edge=True
        bmesh.update_edit_mesh(m)
        status=bpy.ops.uv.follow_active_quads(mode='LENGTH_AVERAGE')
        bpy.ops.object.mode_set(mode='OBJECT')
        if status!={'FINISHED'}:raise LabError('UV operator failed')
        observed=[list(x.uv) for x in m.uv_layers.active.data]
        print('FOLLOW',i,max(math.dist(a,b) for a,b in zip(observed,coords)),flush=True)
        if i<2:return
    for item,value in zip(m.uv_layers.active.data,coords):item.uv=value


def derive(i,req):
    p=req.parameters
    source=bpy.data.objects[VIS[i]]
    budget(len(source.data.polygons),p['level'])
    obj=source.copy()
    obj.data=source.data.copy()
    obj.name=PHY[i]
    bpy.context.scene.collection.objects.link(obj)
    mesh=obj.data
    mesh.name=PHY[i]+'_Mesh'
    obj.pop('survey',None)
    mesh.materials.clear()
    mesh.materials.append(bpy.data.materials[MATS[3]])
    for face in mesh.polygons:face.material_index=0
    mesh.uv_layers.remove(mesh.uv_layers.active)
    for v in mesh.vertices:v.co.z-=.001
    mesh.update()
    base=geometry(mesh)
    start=time.perf_counter()
    if p['level']:
        active(obj)
        mod=obj.modifiers.new('Lab','SUBSURF')
        mod.subdivision_type=p['kind']
        mod.levels=mod.render_levels=p['level']
        mod.boundary_smooth=p['boundary']
        mod.use_creases=False
        mod.uv_smooth='NONE'
        if bpy.ops.object.modifier_apply(modifier=mod.name)!={'FINISHED'}:raise LabError('Apply failed')
    print('PROFILE',i,time.perf_counter()-start,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    obj['ledger']=json.dumps(dict(version=1,tool=req.tool_version,source=req.source_sha256,
        approval=req.approval_id,visual=source.name,physics=obj.name,
        visual_geometry=revision(geometry(source.data)),physics_geometry=revision(geometry(obj.data)),
        pre_subdivision=base,recipe=req.plan_id,evidence=p['evidence'],
        material=revision([x.material_index for x in source.data.polygons]),
        uv=revision([list(x.uv) for x in source.data.uv_layers.active.data]),
        intent=['visible_visual_only','invisible_collision_only'],export=False),sort_keys=True)


def apply(req):
    bpy.context.preferences.edit.use_global_undo=False
    key=req.plan_id
    if key in PROFILES:
        for mat in MATS:
            if mat in bpy.data.materials:raise LabError('Shared material collision')
            bpy.data.materials.new(mat)
        for i,name in enumerate(VIS):
            dress(bpy.data.objects[name],i)
        for i in range(len(VIS)):
            derive(i,req)
    elif key=='stale':
        for v in list(bpy.data.objects[VIS[0]].data.vertices)[-2:]:v.co.z+=.125
    elif key=='appearance':
        for x in bpy.data.objects[VIS[0]].data.uv_layers.active.data:x.uv.y+=1
    elif key=='rebuild':
        old=bpy.data.objects[PHY[0]]
        mesh=old.data
        bpy.data.objects.remove(old,do_unlink=True)
        bpy.data.meshes.remove(mesh)
        derive(0,req)
