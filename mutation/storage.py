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
    root=reject_links(Path(root))
    if not root.is_dir():
        raise LabError('Missing workspace directory')
    def fail_scan(exc):
        raise LabError('Incomplete workspace scan') from exc
    for directory,dirs,files in os.walk(root,followlinks=False,onerror=fail_scan):
        for name in dirs+files:
            count+=1
            if count>256:raise LabError('Workspace entry limit')
            try:
                p=reject_links(Path(directory)/name);st=p.lstat()
            except FileNotFoundError:
                # Blender atomically renames temporary save files. A vanished entry
                # uses no storage; surviving/renamed entries are checked next scan.
                continue
            if getattr(st, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise LabError('Reparse workspace entry')
            if stat.S_ISREG(st.st_mode):
                if st.st_nlink!=1:raise LabError('Aliased workspace artifact')
                if st.st_size>LIMITS['artifact_bytes']:raise LabError('Artifact byte limit')
                total+=st.st_size
            elif not stat.S_ISDIR(st.st_mode):raise LabError('Nonregular artifact')
            if total>limit:raise LabError('Workspace byte limit')
    return total
