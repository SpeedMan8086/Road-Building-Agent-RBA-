"""Stored semantic snapshot of the known synthetic scope, with explicit bounds."""
import bpy
import math
from bridge.contracts import LabError
from bridge.geometry import topology


def plain(value):
    if type(value) in (str,int,float,bool) or value is None: return value
    if isinstance(value,set): return sorted(value)
    return [plain(x) for x in value]


def scalars(value, exclude=()):
    result = {}
    for p in value.bl_rna.properties:
        if p.identifier in exclude or p.is_readonly or p.type not in ('BOOLEAN','INT','FLOAT','STRING','ENUM'):
            continue
        v = getattr(value, p.identifier)
        if getattr(p,"is_array",False): v = list(v)
        if isinstance(v, set): v = sorted(v)
        result[p.identifier] = plain(v)
    return result


def custom(value):
    result = {}
    for k in value.keys():
        v = value[k]
        if type(v) not in (str,int,float,bool): raise LabError('Unsupported custom property')
        result[k] = v
    return result


def capture(*, construction=False, products=False):
    object_cap, vertex_cap, edge_cap, face_cap, attribute_cap = (24, 600, 900, 300, 1200) if construction else (4,64,96,32,128)
    if (len(bpy.data.objects)>object_cap or len(bpy.data.meshes)>object_cap or len(bpy.data.collections)>8
            or len(bpy.data.materials)>(9 if products else 4) or bpy.data.libraries or any(i.source not in ("GENERATED","VIEWER") for i in bpy.data.images) or bpy.data.texts):
        raise LabError('Outside known synthetic scene bounds/resources')
    result = {'scenes': [], 'collections': [], 'objects': [], 'materials': []}
    for s in sorted(bpy.data.scenes,key=lambda x:x.name):
        result['scenes'].append({'name':s.name,'units':scalars(s.unit_settings),
                                'root':s.collection.name,'objects':sorted(o.name for o in s.objects),
                                'children':sorted(c.name for c in s.collection.children)})
    for c in sorted(bpy.data.collections,key=lambda x:x.name):
        result['collections'].append({'name':c.name,'properties':scalars(c), 'custom':custom(c),
                                     'objects':sorted(o.name for o in c.objects),'children':sorted(x.name for x in c.children)})
    for m in sorted(bpy.data.materials,key=lambda x:x.name):
        nodes = None
        if m.node_tree:
            if len(m.node_tree.nodes)>8: raise LabError('Material node bound')
            nodes = {'nodes':[{'name':n.name,'type':n.bl_idname,'properties':scalars(n),
                               'inputs':[scalars(x) for x in n.inputs]} for n in m.node_tree.nodes],
                     'links':[[l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier] for l in m.node_tree.links]}
        result['materials'].append({'name':m.name,'properties':scalars(m),'custom':custom(m),'nodes':nodes})
    for o in sorted(bpy.data.objects,key=lambda x:x.name):
        if o.type != 'MESH' or o.animation_data or o.constraints or o.data.shape_keys:
            raise LabError('Only fixed unanimated synthetic meshes permitted')
        if products and o.name.startswith(('LAB_VisualRoad_', '1ROAD_PHYSICSROAD_')):continue
        m=o.data
        if len(m.vertices)>vertex_cap or len(m.edges)>edge_cap or len(m.polygons)>face_cap or len(m.uv_layers)>2:
            raise LabError('Synthetic mesh bounds exceeded')
        m.calc_loop_triangles()
        item={'name':o.name,'properties':scalars(o), 'custom':custom(o),
              'world_matrix':[list(r) for r in o.matrix_world],
              'collections':sorted(c.name for c in o.users_collection),
              'materials':[slot.material.name if slot.material else None for slot in o.material_slots],
              'modifiers':[{'name':x.name,'type':x.type,'properties':scalars(x)} for x in o.modifiers],
              'mesh':{'name':m.name,'properties':scalars(m),'custom':custom(m),
                      'vertices':[{'co':list(v.co),'properties':scalars(v,('co',))} for v in m.vertices],
                      'edges':[{'indices':list(e.vertices),'properties':scalars(e,('vertices',))} for e in m.edges],
                      'faces':[{'indices':list(p.vertices),'properties':scalars(p)} for p in m.polygons],
                      'uv':[{'name':u.name,'active_render':u.active_render,'values':[list(x.uv) for x in u.data]} for u in m.uv_layers],
                      'attributes':[]}}
        # Every stored attribute except position (separately scoped above).
        for a in m.attributes:
            if a.name == 'position': continue
            if len(a.data)>attribute_cap: raise LabError('Attribute bound')
            item['mesh']['attributes'].append({'name':a.name,'domain':a.domain,'type':a.data_type,
                                              'data':[scalars(x) for x in a.data]})
        item['mesh']['attributes'].sort(key=lambda x:x['name'])
        vs=[v['co'] for v in item['mesh']['vertices']]
        es=[e['indices'] for e in item['mesh']['edges']]
        fs=[p['indices'] for p in item['mesh']['faces']]
        item['derived']={'topology':topology(len(vs),es,fs), 'face_normals':[list(p.normal) for p in m.polygons],
                         'face_areas':[p.area for p in m.polygons],
                         'triangles':[list(t.vertices) for t in m.loop_triangles],
                         'triangle_normals':[list(t.normal) for t in m.loop_triangles],
                         'triangle_areas':[t.area for t in m.loop_triangles]}
        result['objects'].append(item)
    return result
