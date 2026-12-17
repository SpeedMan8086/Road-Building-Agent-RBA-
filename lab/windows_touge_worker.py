"""Fixed synthetic touge001 worker for a dedicated staged Windows checkout."""
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bridge.contracts import LabError
from lab.windows_touge import decode


def construct():
    if sys.platform != "win32":
        raise LabError("Windows touge worker only")
    from mutation.blender.common import job, open_input
    from construction.blender.operations import apply
    from construction.blender.sentinel import save_construction

    root, data = job()
    request = decode(data)
    open_input(root, data)
    apply(request)
    save_construction(root, creating=False)


if __name__ == "__main__":
    construct()
