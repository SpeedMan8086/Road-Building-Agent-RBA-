"""Fixed worker IO. No approvals, keys or journal are passed to Blender."""
from pathlib import Path
import sys
import bpy
from bridge.contracts import bounded_json,bounded_hash,LabError,encode_report
from lab.contracts import workspace_file


def job():
    args=sys.argv[sys.argv.index('--')+1:]
    if len(args)!=1: raise LabError('Expected fixed workspace')
    root=Path(args[0])
    data=bounded_json(root/'job.json',65536)
    if bpy.context.preferences.filepaths.use_scripts_auto_execute: raise LabError('Autoexec enabled')
    return root,data


def open_input(root,data):
    p=workspace_file(root,'input.blend',existing=True)
    if bounded_hash(p,16*1024*1024)!=data['input_sha256']: raise LabError('Worker input mismatch')
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    if bpy.data.libraries or any(i.source not in ("GENERATED","VIEWER") for i in bpy.data.images) or bpy.data.texts: raise LabError('External resources prohibited')


def save(root):
    p=workspace_file(root,'candidate.blend')
    bpy.context.preferences.filepaths.save_version=0
    # Explicit IDs preserve zero-user materials that save_as_mainfile purges.
    # No fake-user flags are changed. This produces a .blend independently reopened below.
    ids=set()
    for name in ('scenes','objects','meshes','materials','collections','worlds','node_groups'):
        ids.update(getattr(bpy.data,name))
    bpy.data.libraries.write(str(p),ids,fake_user=False,compress=False)
    bounded_hash(p,16*1024*1024)


def save_guard(root, *, creating):
    """Only the two fixed ENG-004 guard workers. Preserve the Cloud writer."""
    if sys.platform != 'win32':
        return save(root)
    p=workspace_file(root,'candidate.blend')
    mats={material.name:material for material in bpy.data.materials}
    if set(mats)!={'Material','Protected_Material'} or mats['Protected_Material'].use_fake_user:
        raise LabError('Unexpected guard materials')
    # Establish the new synthetic fixture before the signed baseline. Never
    # repair or re-flag a material during the challenge transaction.
    if creating:
        mats['Material'].use_fake_user=True
    if not mats['Material'].use_fake_user:
        raise LabError('Guard material retention missing')
    bpy.context.preferences.filepaths.save_version=0
    saved=bpy.ops.wm.save_as_mainfile(filepath=str(p),check_existing=True)
    if saved!={'FINISHED'} or not p.is_file() or not p.stat().st_size:
        raise LabError('Guard project save failed')
    bounded_hash(p,16*1024*1024)


def write(root,name,data):
    with workspace_file(root,name).open('xb') as f: f.write(encode_report(data,2*1024*1024))


def change(root,data):
    from mutation.contracts import parse_request
    request=parse_request(data['request'])
    open_input(root,data)
    obj=bpy.data.objects.get(request.object_id)
    if obj is None or obj.type!='MESH' or len(obj.data.vertices)!=22: raise LabError('Wrong target')
    for station,span in zip(request.stations,request.spans_m):
        l,r=obj.data.vertices[2*station:2*station+2]
        center=(l.co.y+r.co.y)/2
        l.co.y=center+span/2; r.co.y=center-span/2
    obj.data.update()
