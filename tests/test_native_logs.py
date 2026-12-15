"""Synthetic diagnostics only. Never start Blender or read workstation artifacts."""
from pathlib import Path
import unittest
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lab.contracts import LabError
from lab.windows_native import diagnostics


def sample(work, stage):
    footer = "Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)\n\nBlender quit\n"
    if stage == "create":
        return 'Info: Saved as "road001.blend"\r\n' + footer
    read = f'00:00.532  blend            | Read blend: "{work / "road001.blend"}"\n'
    if work.name == "nominal":
        return read + footer
    script = work.parent / "fixed/lab/blender/verify_road.py"
    return (read + "Traceback (most recent call last):\r\n"
            f'  File "{script}", line 106, in <module>\r\n'
            "    main()\r\n    ~~~~^^\r\n"
            f'  File "{script}", line 103, in main\r\n'
            '    raise ValueError("Synthetic road validation failed: " + ", ".join(errors))\r\n'
            "ValueError: Synthetic road validation failed: coordinates\r\n\n"
            f"Error: script failed, file: '{script}', exiting.\n" + footer)


class NativeLogs(unittest.TestCase):
    def test_extra_diagnostics(self):
        # Reproduce the reviewed negative matcher gap independently of path parsing.
        log = sample(Path("test lab/coordinate_shift"), "verify")
        for extra in ("WARNING: extra", "warning: extra", "unrelated", "Warning: extra"):
            with self.subTest(extra=extra), self.assertRaises(LabError):
                diagnostics(Path("test lab/coordinate_shift"), "verify", 17, ["coordinates"], extra + "\n" + log)

    def test_complete_transcripts(self):
        from lab.windows_native import validate_transcript
        for case in ("nominal", "coordinate_shift"):
            work = Path("test lab") / case
            for stage in ("create", "verify"):
                good = sample(work, stage)
                validate_transcript(work, stage, good)
                for bad in ("", good[:-1], good + "\n", good * 2,
                            good.replace("road001", "other"), good.replace("5.3.1", "5.3.2"),
                            good.replace("Blender quit", "WARNING: bad\nBlender quit"),
                            "noise\n" + good, good + "warning: extra", good + "\x00"):
                    with self.subTest(stage=stage, case=case, bad=bad), self.assertRaises(LabError):
                        validate_transcript(work, stage, bad)

    def test_specific_negative(self):
        from lab.windows_native import validate_transcript
        work = Path("test lab/coordinate_shift")
        good = sample(work, "verify")
        for bad in (good.replace("line 103", "line 102"), good.replace("coordinates", "units"),
                    good.replace("verify_road", "other"), good.replace("00:00.532", "99:88.888"),
                    good.replace("Traceback", "WARNING\nTraceback"), sample(work, "create")):
            with self.assertRaises(LabError):
                validate_transcript(work, "verify", bad)
