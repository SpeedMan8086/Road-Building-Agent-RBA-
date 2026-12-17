"""Disposable NTFS inventories and a mock probe only. No installed runtime."""
import hashlib
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from lab import windows_profile as win, windows_runtime_census as census
from lab.contracts import LabError


@unittest.skipUnless(sys.platform == "win32", "Windows file stream enumeration")
class Census(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "runtime"
        self.sub = self.root / "lib"
        self.sub.mkdir(parents=True)
        self.path = self.sub / "a.dat"
        self.path.write_bytes(b"sample")
        self.files = {"lib/a.dat": hashlib.sha256(b"sample").hexdigest()}
        self.sizes = {"lib/a.dat": 6}
        self.probe = Mock()

    def call(self):
        self.probe(census.staged(self.root, self.files, self.sizes))

    def deny(self):
        with self.assertRaises((OSError, LabError)):
            self.call()
        self.probe.assert_not_called()

    def test_clean(self):
        self.call()
        result = self.probe.call_args.args[0]
        self.assertEqual([result[k] for k in ("files","directories","bytes","streams")],
                         [1,1,6,0])

    def test_source_exception_never_copied(self):
        src = self.root.parent / "source"
        (src / "lib/__pycache__").mkdir(parents=True)
        (src / "lib/a.dat").write_bytes(b"sample")
        (src / "lib/__pycache__/x.pyc").write_bytes(b"opaque")
        Path(str(src / "lib/a.dat")+":Zone.Identifier").write_bytes(b"tag")
        self.path.unlink()
        with patch.object(census, "SOURCE", None):
            with self.assertRaises(LabError), census.source(src,self.files,self.sizes):
                self.fail("missing source pin admitted")
        with win.Custody() as held:
            observed = census.collect(src,self.files,self.sizes,held,source=True)
        with patch.object(census,"SOURCE",observed), census.source(src,self.files,self.sizes):
            for n,h in self.files.items():
                win.copy_verified(src/n,self.root/n,self.sizes[n],h)
        self.call()
        (src / "lib/__pycache__/x.pyc").write_bytes(b"change")
        with patch.object(census,"SOURCE",observed), self.assertRaises(LabError):
            with census.source(src,self.files,self.sizes):
                self.fail("changed exception admitted")

    def test_extra_file(self):
        (self.root / "cache.pyc").touch()
        self.deny()

    def test_empty_dir(self):
        (self.root / "__pycache__").mkdir()
        self.deny()

    def test_streams(self):
        for p in (self.path, self.sub, self.root):
            ads = Path(str(p)+":unexpected")
            ads.write_bytes(b"")
            try:
                with self.subTest(p=p.name):
                    self.deny()
            finally:
                ads.unlink()

    def test_hardlink(self):
        (self.root.parent / "alias").hardlink_to(self.path)
        self.deny()

    def test_wrong_spelling(self):
        self.files["lib/A.dat"] = self.files.pop("lib/a.dat")
        self.sizes = {"lib/A.dat": 6}
        self.deny()

    def test_missing(self):
        self.path.unlink()
        self.deny()

    def test_same_length_change(self):
        self.path.write_bytes(b"Sample")
        self.deny()

    def test_size(self):
        self.path.write_bytes(b"short")
        self.deny()

    def test_enumeration_error(self):
        with patch.object(census.os,"scandir",side_effect=PermissionError):
            self.deny()

    def test_stream_error(self):
        with patch.object(census,"streams",side_effect=PermissionError):
            self.deny()

    def test_read_error(self):
        with patch.object(census,"read_file",side_effect=PermissionError):
            self.deny()

    def test_drift(self):
        original = census.read_file
        def read(*args):
            result = original(*args)
            (self.sub/"late").touch()
            return result
        with patch.object(census,"read_file",read):
            self.deny()

    def test_reparse_attribute_before_descent(self):
        original = census.metadata
        def marked(p):
            row = original(p)
            if p == self.sub:
                row[5] |= 0x400
            return row
        with patch.object(census,"metadata",marked), patch.object(census,"read_file") as read:
            self.deny()
            read.assert_not_called()

    def test_real_junction(self):
        import _winapi
        target = self.root.parent / "other"
        target.mkdir()
        _winapi.CreateJunction(str(target), str(self.root / "linked"))
        self.deny()

    def test_late_stream(self):
        original = census.read_file
        def change(*args):
            h = original(*args)
            Path(str(self.root)+":late").write_bytes(b"added")
            return h
        with patch.object(census,"read_file",change):
            self.deny()

    def test_invalid_file_stream_result(self):
        with patch.object(census,"query",return_value=bytes(64)), self.assertRaises(LabError):
            census.streams(None,None,False)

    def test_real_stage_size(self):
        # Exact cardinality and byte budget, synthetic zero-filled files only.
        with TemporaryDirectory() as folder:
            tree = Path(folder).resolve()
            files, sizes = {}, {}
            count = 6514
            limit = 875004391
            lengths = [limit//count,limit//count+1]
            hashes = {n:hashlib.sha256(bytes(n)).hexdigest() for n in lengths}
            for i in range(count):
                p = tree / str(i%981) / str(i)
                if i < 981:
                    p.parent.mkdir()
                size = lengths[int(i < limit%count)]
                with p.open("xb") as f:
                    f.truncate(size)
                name = p.relative_to(tree).as_posix()
                files[name],sizes[name] = hashes[size],size
            result = census.staged(tree,files,sizes)
            self.assertEqual((result["files"],result["directories"],result["bytes"],result["streams"]),
                             (6514,981,875004391,0))
