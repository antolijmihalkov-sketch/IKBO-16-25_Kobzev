"""Verify the machine code against the published byte sequences."""

import unittest

from src.assembly import parse_program
from src.codec import decode_program, encode
from tests.test_assembly import ROOT

REFERENCE = bytes.fromhex("F8 6E 00 00 5A 04 00 00 8F 25 00 00 9D 37 00 00")


class CodecTests(unittest.TestCase):
    """Checks for exact encoding, decoding and invalid binary input."""

    def test_reference_encoding(self):
        """Match all four published byte sequences and round-trip them."""
        source = (ROOT / "examples" / "spec.asm").read_text(encoding="utf-8")
        program = parse_program(source)
        self.assertEqual(b"".join(map(encode, program)), REFERENCE)
        self.assertEqual(list(decode_program(REFERENCE)), program)

    def test_invalid_binary(self):
        """Reject truncated instructions, unknown opcodes and reserved bits."""
        samples = (
            (b"\x18", "length"),
            (bytes.fromhex("00 00 00 00"), "unknown opcode"),
            (bytes.fromhex("1A 08 00 00"), "reserved"),
            (bytes.fromhex("18 00 00 20"), "reserved"),
        )
        for binary, message in samples:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    list(decode_program(binary))
