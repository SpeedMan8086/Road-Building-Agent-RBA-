"""Exclusive bounded durable files and bounded workspace accounting."""
import os
from pathlib import Path
import stat
from bridge.contracts import bounded_hash,regular_file,reject_links,encode_report,LabError
from mutation.contracts import LIMITS


def sync_dir(root):
    if os.name=='posix':
        fd=os.open(root,os.O_RDONLY)
        try: os.fsync(fd)
        finally: os.close(fd)


def write(path,data):
    p=reject_links(Path(path))
    with p.open('xb') as f:
        f.write(encode_report(data,LIMITS['report_bytes']));f.flush();os.fsync(f.fileno())
    sync_dir(p.parent)


def copy(source,target,expected):
    source=regular_file(source,LIMITS['input_bytes']);target=reject_links(Path(target))
    with source.open('rb') as r,target.open('xb') as w:
        count=0
        while block:=r.read(65536):
            count+=len(block)
            if count>LIMITS['input_bytes']:raise LabError('Oversized copy')
            w.write(block)
        w.flush();os.fsync(w.fileno())
    if bounded_hash(target,LIMITS['input_bytes'])!=expected:raise LabError('Copy hash mismatch')
    target.chmod(0o400);sync_dir(target.parent)


def check_storage(root,limit=LIMITS['workspace_bytes']):
    total=0;count=0
    for directory,dirs,files in os.walk(reject_links(Path(root)),followlinks=False):
        for name in dirs+files:
            count+=1
            if count>256:raise LabError('Workspace entry limit')
            try:
                p=reject_links(Path(directory)/name);st=p.lstat()
            except FileNotFoundError:
                # Blender atomically renames temporary save files. A vanished entry
                # uses no storage; surviving/renamed entries are checked next scan.
                continue
            if stat.S_ISREG(st.st_mode):
                if st.st_size>LIMITS['artifact_bytes']:raise LabError('Artifact byte limit')
                total+=st.st_size
            elif not stat.S_ISDIR(st.st_mode):raise LabError('Nonregular artifact')
            if total>limit:raise LabError('Workspace byte limit')
    return total
