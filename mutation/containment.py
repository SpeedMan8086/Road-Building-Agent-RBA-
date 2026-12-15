"""Fixed Linux exec wrapper: real rlimits and seccomp, no privilege escalation.

Filesystem namespacing is unavailable here; known synthetic inputs only.
"""
import ctypes
import errno
import os
from pathlib import Path
import sys


def parent_death_guard():
    """Linux kills the immediate worker if its orchestration parent dies."""
    import signal
    parent=os.getppid()
    libc=ctypes.CDLL(None,use_errno=True)
    if libc.prctl(1,signal.SIGKILL,0,0,0)!=0:raise RuntimeError("Parent-death guard unavailable")
    if os.getppid()!=parent:raise RuntimeError("Orchestration parent already died")


def restrict():
    if sys.platform != 'linux': raise RuntimeError('Mutation containment requires reviewed Linux profile')
    parent_death_guard()
    os.umask(0o077) # New worker artifacts remain private even under permissive host defaults.
    import resource
    resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024*1024,16*1024*1024))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_CPU,(60,60))
    resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
    lib=ctypes.CDLL('libseccomp.so.2',use_errno=True)
    lib.seccomp_init.argtypes=[ctypes.c_uint32];lib.seccomp_init.restype=ctypes.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes=[ctypes.c_char_p];lib.seccomp_syscall_resolve_name.restype=ctypes.c_int
    lib.seccomp_rule_add.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint]
    lib.seccomp_load.argtypes=[ctypes.c_void_p];lib.seccomp_release.argtypes=[ctypes.c_void_p]
    ctx=lib.seccomp_init(0x7fff0000)
    if not ctx: raise RuntimeError('seccomp init failed')
    try:
        for name in ('socket','socketpair','connect','bind','listen','accept','accept4','setsid','setpgid','ptrace'):
            nr=lib.seccomp_syscall_resolve_name(name.encode())
            if nr<0 or lib.seccomp_rule_add(ctx,0x50000|errno.EPERM,nr,0)!=0:
                raise RuntimeError('seccomp rule unavailable: '+name)
        if lib.seccomp_load(ctx)!=0: raise RuntimeError('seccomp load failed')
    finally: lib.seccomp_release(ctx)


def main():
    # Internal fixed stages only. No caller-chosen executable/script.
    root=Path(__file__).resolve().parents[1]
    if len(sys.argv)!=3 or sys.argv[1] not in ('mutate','inspect','create_guard','corrupt','interrupted','probe','construction_source','construction_mutate','construction_inspect','construction_corrupt','boundary_source','boundary_mutate','boundary_inspect','boundary_corrupt','products_source','products_mutate','products_inspect','products_corrupt','geo_source','geo_mutate','geo_inspect','geo_corrupt','references_mutate','references_inspect','references_corrupt'):
        raise ValueError('Invalid engineering stage')
    stage,workspace=sys.argv[1:]
    restrict()
    if stage.startswith('products_'):
        script=root/'products/blender'/(stage.removeprefix('products_')+'.py')
    elif stage.startswith('references_'):
        script=root/'references/blender'/(stage.removeprefix('references_')+'.py')
    elif stage.startswith('geo_'):
        script=root/'geo/blender'/(stage.removeprefix('geo_')+'.py')
    elif stage.startswith('boundary_'):
        script=root/'boundary/blender'/(stage.removeprefix('boundary_')+'.py')
    elif stage.startswith('construction_'):
        script=root/'construction/blender'/(stage.removeprefix('construction_')+'.py')
    else:
        script=root/('lab/blender/probe.py' if stage=='probe' else f'mutation/blender/{stage}.py')
    print('ENG004_CONTAINMENT=seccomp_network_and_group_denial,rlimit_fsize_cpu_as_core',flush=True)
    os.execve('/usr/bin/blender',['/usr/bin/blender','--background','--factory-startup','--disable-autoexec',
              '--threads','1','--python-exit-code','17','--python',str(script),'--',workspace],dict(os.environ))


if __name__=='__main__': main()
