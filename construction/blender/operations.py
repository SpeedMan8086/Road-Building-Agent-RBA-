"""Fixed Blender adapter over reusable deterministic construction functions."""
import json,math
import bpy
from construction.geometry import seed,extrude,edge_adjust,bank_section,shape_axis,strip,Segment,Sampling,validate_strip
from bridge.contracts import LabError


def install(name,vertices,faces,existing=False):
    if existing:
        obj=bpy.data.objects[name];mesh=obj.data
        if mesh.uv_layers or mesh.materials or obj.modifiers or any(a.name not in ('position','.edge_verts','.corner_vert','.corner_edge','.select_vert','.select_edge','.select_poly','sharp_face') for a in mesh.attributes):
            raise LabError('Unmodeled append attributes denied')
        mesh.clear_geometry();mesh.from_pydata(vertices,[],faces);mesh.update()
    else:
        if name in bpy.data.objects:raise LabError('Existing object creation collision')
        mesh=bpy.data.meshes.new(name+'_Mesh');mesh.from_pydata(vertices,[],faces);mesh.update()
        obj=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(obj)
    return obj


def apply(request):
    p=request.parameters;kind=request.plan_id
    if kind=='primitives':
        for name,params in p['primitive_objects'].items():
            v,f=seed(params['origin'],params['heading'],params['width'],params['length'])
            if 'initial_bank' in params:v[0:2]=bank_section(*v[:2],params['initial_bank'])
            if 'edit' in params:
                edit=dict(params['edit']);target=edit.pop('target');v[0:2]=edge_adjust(*v[:2],target,**edit)
            if 'bank' in params:
                for i in range(0,len(v),2):v[i:i+2]=bank_section(*v[i:i+2],params['bank'])
            for ext in params.get('extensions',[]):v,f=extrude(v,f,(len(v)-2,len(v)-1),**ext)
            validate_strip(v,f)
            obj = install(name,v,f)
            obj.hide_render = False
            obj.hide_viewport = False
            obj.visible_camera = True
    elif kind=='interpolation':
        for name,settings in p['targets'].items():
            o=bpy.data.objects[name];v=[tuple(x.co) for x in o.data.vertices]
            for side in (0,1):
                shaped=shape_axis(v[side::2],p['parameters'],p['anchors'],**settings)
                for i,xyz in enumerate(shaped):o.data.vertices[2*i+side].co=xyz
            o.data.update()
    else:
        v,f,stations=strip([Segment(**s) for s in p['segments']],Sampling(**p['sampling']),p['origin'],p['heading'])
        if p['append_existing']:
            obj=bpy.data.objects[p['target']];old=[tuple(x.co) for x in obj.data.vertices]
            if len(old)!=4 or any(abs(a-b)>1e-5 for x,y in zip(old[-2:],v[:2]) for a,b in zip(x,y)):raise LabError('Protected seam mismatch')
            # First generated segment is a seed; add it and subsequent generated stations to the shared seam.
            seed_v,seed_f=seed((0.,0.,0.),0.,6.,4.)
            if any(abs(a-b)>1e-5 for x,y in zip(v[:2],seed_v[:2]) for a,b in zip(x,y)):raise LabError('Seed seam mismatch')
            # Compose the existing tools: seed defines the end of the first section;
            # adaptive anchors refine it, shared-edge extrusions extend the road,
            # and explicit fixed-width banking sets only newly created elevations.
            for i,s in enumerate(stations):
                if s['segment']==0 and s['u']==1.:v[2*i:2*i+2]=seed_v[2:]
            built=old;built_faces=[tuple(p.vertices) for p in obj.data.polygons]
            for i in range(2,len(v),2):
                left,right=v[i:i+2];center=[(a+b)/2 for a,b in zip(left,right)]
                previous=[(a+b)/2 for a,b in zip(built[-2],built[-1])]
                width=math.hypot(left[0]-right[0],left[1]-right[1])
                heading=math.atan2(-(left[0]-right[0]),left[1]-right[1])
                built,built_faces=extrude(built,built_faces,(len(built)-2,len(built)-1),[a-b for a,b in zip(center,previous)],width,heading)
                built[-2:]=bank_section(*built[-2:],math.atan2(left[2]-right[2],width))
            v,f=built,built_faces
            validate_strip(v,f)
            stations=[{'segment':-1,'u':0.,'chainage':0.}]+[{**s,'chainage':s['chainage']+4} for s in stations]
        obj=install(p['target'],v,f,p['append_existing'])
