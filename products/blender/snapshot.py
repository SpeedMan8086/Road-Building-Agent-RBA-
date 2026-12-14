"""Compact complete road arrays with Blender's persisted triangulation."""
import bpy
from mutation.blender.snapshot import capture as base,custom
from bridge.contracts import LabError
from products.plans import VIS,PHY
from mutation.contracts import revision


def geometry(m):
    return dict(v=[list(x.co) for x in m.vertices],f=[list(x.vertices) for x in m.polygons])


def capture():
    result=base(construction=True,products=True)
    result['material_users']={m.name:m.users for m in bpy.data.materials}
    roads=result['roads']={}
    for name in VIS+PHY:
        o=bpy.data.objects.get(name)
        if not o:continue
        m=o.data
        if (len(m.vertices)>2400 or len(m.edges)>4400 or len(m.polygons)>2048 or
            len(m.loops)>8192 or len(m.uv_layers)>1 or m.users!=1 or o.modifiers or
            any(a.name.startswith('crease') for a in m.attributes)):
            raise LabError('Unsupported mesh bounds, alias, crease or modifier')
        m.calc_loop_triangles()
        roads[name]=dict(**geometry(m),mesh=m.name,world=[list(r) for r in o.matrix_world],
            groups=sorted(c.name for c in o.users_collection),custom=custom(o),
            edges=[list(e.vertices) for e in m.edges],
            triangles=[list(t.vertices) for t in m.loop_triangles],
            slots=[x.name for x in m.materials],indices=[p.material_index for p in m.polygons],
            uv={l.name:[list(x.uv) for x in l.data] for l in m.uv_layers})
    return result
