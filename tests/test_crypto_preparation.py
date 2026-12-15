"""RFC 8032 section 7.1 public verification vectors. No signing material or provider loading on Windows."""
import sys
import unittest
from unittest.mock import patch

from governance import ed25519 as ed

# https://www.rfc-editor.org/rfc/rfc8032#section-7.1
VECTORS = (
    ("d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a", "",
     "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
     "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"),
    ("3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c", "72",
     "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da"
     "085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"),
)


def check_vectors(verify):
    for row in VECTORS:
        public, message, sig = map(bytes.fromhex, row)
        if verify(public, message, sig) is not None:
            raise AssertionError("Unexpected verifier return")
        for bad in ((public, message+b"!", sig),
                    (public, message, bytes([sig[0]^1])+sig[1:]),
                    (public, message, sig[:32]+b"\xff"*32),
                    (bytes([public[0]^1])+public[1:], message, sig)):
            try:
                verify(*bad)
            except ValueError:
                continue
            raise AssertionError("Modified vector accepted")


class CryptoPreparation(unittest.TestCase):
    def test_reject_before_backend(self):
        pub, msg, sig = map(bytes.fromhex, VECTORS[1])
        with patch.object(ed, "backend", side_effect=ed.Unavailable) as backend:
            for args in ((pub[:-1], msg, sig), (pub, msg, sig+b"!"), (bytearray(pub), msg, sig),
                         (pub, msg, bytearray(sig)), (pub, bytearray(msg), sig),
                         (pub, None, sig), (pub, "r", sig)):
                with self.subTest(kind=type(args[1])), self.assertRaises(ValueError):
                    ed.verify(*args)
            backend.assert_not_called()

    def test_unavailable_denies(self):
        with patch.object(ed, "backend", side_effect=ed.Unavailable), self.assertRaises(ed.Unavailable):
            ed.verify(*map(bytes.fromhex, VECTORS[0]))

    def test_oracle_detects_unconditional_acceptance(self):
        with self.assertRaises(AssertionError):
            check_vectors(lambda *_: None)

    @unittest.skipUnless(sys.platform.startswith("linux"), "Reviewed Linux provider required")
    def test_public_vectors(self):
        check_vectors(ed.verify)
