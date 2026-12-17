"""Disposable rows and inert byte strings only."""
import hashlib
import struct
import unittest

from lab.post_inventory import LabError, cache_pair, inventory


class Evidence(unittest.TestCase):
    def test_exact_tree(self):
        files = {"tx/empty": hashlib.sha256(b"").hexdigest()}
        dirs = {"tx", "home", "home/TEMP"}
        table = dict.fromkeys(dirs) | files
        inventory(files, dirs, table)
        for bad in ({"home/new": files["tx/empty"]}, {"home/sub": None},
                    {"tx/empty": None}, {"home": "0"*64}, {"tx/empty": "b"*64}):
            with self.assertRaises(LabError):
                inventory(files, dirs, table | bad)
        for name in table:
            with self.assertRaises(LabError):
                inventory(files, dirs, {k: v for k, v in table.items() if k != name})

    def test_invalid_expectation(self):
        for name in ("../x", "/x", "tx//x", "tx/X.", "tx/x:ads", "unlisted/x",
                     "tx\\x", "tx", "tx/EMPTY", 1):
            files = {"tx/empty": "0"*64, name: "1"*64}
            with self.assertRaises(LabError):
                inventory(files, {"tx"}, files | {"tx": None})

    def test_cache_relocation(self):
        name = "lib/__pycache__/x.cpython-313.pyc"
        sources = {"lib/x.py": (1_000_000_000, 2_000_000_000, 27)}
        old, new = "tmpdeadbeef", "tmp01234567"

        def blob(stage, ts):
            raw = struct.pack("<4sIII", bytes.fromhex("f30d0d0a"), 0, ts, 27)
            return raw + (f"/{stage}/runtime/x\\{stage}\\runtime\\x/{old}/keep").encode()

        before, after = blob(old, 1), blob(new, 2)
        cache_pair(name, sources, before, after, old, new)
        for i in (0, 4, 8, 12, 16, -1):
            for prior in (True, False):
                b = bytearray(before if prior else after)
                b[i] ^= 1
                with self.assertRaises(LabError):
                    cache_pair(name, sources, bytes(b) if prior else before,
                               after if prior else bytes(b), old, new)
        for wrong in (name.upper(), "other/" + name, name.replace("313", "312")):
            with self.assertRaises(LabError):
                cache_pair(wrong, sources, before, after, old, new)
        with self.assertRaises(LabError):
            cache_pair(name, sources, before, after.replace(old.encode(), new.encode()), old, new)
