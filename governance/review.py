"""Independent reconstruction from live pinned originals and reviewed redline."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
from rba._doctrine_pins import DOCUMENT_PINS
from rba.doctrine import load_doctrine

ROOT=Path(__file__).resolve().parents[1]
BUNDLE=ROOT/'governance/ns110'
RELEASE='620e98b4c3be992822e9b09380ebec3ea9b74e94443e5d04d82e6d993bc146d3'
PROPOSAL='a830ffe5cc14f7af619e3b25a3bac8127ada0b25'
POLICY='gov001:synthetic:no-writes:protect-connected-components:v1'


def check(condition):
    if not condition:
        raise ValueError('Governance verification denied')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii')


def safe(path,private=False):
    for item in (path,*path.parents):
        check(not item.is_symlink() and not item.is_junction())
    info=path.lstat()
    check(stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode))
    if os.name=='posix':
        check(not info.st_mode & (0o077 if private else 0o022))
        if private:
            check(info.st_uid==os.getuid())
    if path.is_file():
        check(info.st_size<=65536 and info.st_nlink==1)


def inventory(base,private=False):
    safe(base,private)
    result={}
    for p in base.rglob('*'):
        safe(p,private)
        if p.is_file():
            result[p.relative_to(base).as_posix()]=digest(p.read_bytes())
    directories={str(Path(name).parent.as_posix()) for name in result}
    directories.update(a.as_posix() for name in result for a in Path(name).parents)
    check(all(d.relative_to(base).as_posix() in directories for d in base.rglob('*') if d.is_dir()))
    return result


def reconstruct():
    check(load_doctrine(ROOT).version=='1.0.0')
    files=inventory(BUNDLE)
    check(digest(encode(files))=='d79815fd29cd86b4e67569e6d47c3284589c56cabff7f59f1f36ec71b6fe89f3')
    check(files['release.json']==RELEASE)
    record=json.loads((BUNDLE/'release.json').read_bytes())
    check(record['original']==dict(DOCUMENT_PINS) and record['version']=='1.1.0')
    proposal=(ROOT/'docs/engineering/ENG-008_DOCTRINE_PROPOSAL.md').read_bytes()
    check(hashlib.sha1(b'blob '+str(len(proposal)).encode()+b'\0'+proposal).hexdigest()==PROPOSAL)
    edits=re.findall(r'^### (.+) L(\d+)\n\n```diff\n-(.*)\n\+(.*)\n',proposal.decode(),re.M)
    check(len(edits)==len({(p,i) for p,i,a,b in edits})==19)
    expected={'release.json','README.md','.gitattributes'}
    for name,h in DOCUMENT_PINS:
        raw=(ROOT/name).read_bytes()
        lines=raw.splitlines(keepends=True)
        for path,i,before,after in edits:
            if path==name:
                check(lines[int(i)-1]==(before+'\n').encode())
                lines[int(i)-1]=(after+'\n').encode()
        candidate=b''.join(lines)
        for label,data in [('archive',raw),('candidate',candidate)]:
            key=f'{label}/{name}.txt'
            expected.add(key)
            check(files.get(key)==digest(data)==record['original' if label=='archive' else label][name])
    check(set(files)==expected and set(record['candidate'])==set(record['original']))
    return record,files


def protection(operation,target,graph,approved):
    """Undirected closure covers incoming uses of shared mutable data."""
    def identifier(value):
        return (type(value) is str and 1 <= len(value) <= 128
                and re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*', value) is not None)

    if (type(operation) is not str or operation != 'inspect_for_protection'
            or not identifier(target) or type(graph) is not dict or not 1 <= len(graph) <= 128
            or type(approved) not in (tuple, list, set, frozenset)
            or not 1 <= len(approved) <= 128
            or not all(map(identifier, approved)) or not all(map(identifier, graph))):
        return False
    for node in graph.values():
        if (type(node) is not tuple or len(node) != 2
                or type(node[0]) is not str or node[0] not in ('visual','physics','unknown')
                or type(node[1]) is not tuple or len(node[1]) > 128
                or not all(map(identifier, node[1]))):
            return False
    if target not in approved or not set(approved) <= graph.keys():
        return False
    edges={k:set() for k in graph}
    for key, node in graph.items():
        if len(set(node[1])) != len(node[1]):
            return False
        for other in node[1]:
            if other not in graph:
                return False
            edges[key].add(other)
            edges[other].add(key)
    seen=set()
    pending=[target]
    while pending:
        key=pending.pop()
        if key in seen:
            continue
        if graph[key][0]!='visual':
            return False
        seen.add(key)
        pending.extend(edges[key]-seen)
    return True
