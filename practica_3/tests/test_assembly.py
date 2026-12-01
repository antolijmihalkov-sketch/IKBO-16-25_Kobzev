"""Verify the intermediate representation and input diagnostics."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from assembly import Operation, parse_program


class AssemblyTests(unittest.TestCase):
    """Checks for the algebraic source format."""

    def test_reference_fields(self):
        """Parse all four examples into the reference A and B pairs."""
        source = (ROOT / "examples" / "spec.asm").read_text(encoding="utf-8")
        fields = [
            (item.operation.opcode, item.operand)
            for item in parse_program(source)
        ]
        self.assertEqual(fields, [(24, 887), (26, 34), (15, 300), (29, 444)])

    def test_operand_boundaries(self):
        """Accept each largest operand and reject the next value."""
        formats = (
            "acc = {}", "acc = mem[acc + {}]",
            "mem[{}] = acc", "acc = min(acc, mem[{}])",
        )
        for operation, template in zip(Operation, formats):
            with self.subTest(operation=operation):
                limit = 1 << operation.width
                self.assertEqual(
                    parse_program(template.format(limit - 1))[0].operand,
                    limit - 1,
                )
                with self.assertRaisesRegex(ValueError, "line 1"):
                    parse_program(template.format(limit))

    def test_comments_and_spacing(self):
        """Allow whitespace, full-line comments and inline comments."""
        parsed = parse_program("# comment\n\n acc=mem[ acc+0 ] # read")
        self.assertEqual(parsed[0].operation, Operation.READ)
        self.assertEqual(parsed[0].operand, 0)
        self.assertEqual(len(parsed), 1)

    def test_invalid_syntax(self):
        """Report the original line for malformed source."""
        for line in ("acc = -1", "acc = 1.5", "acc = other", "mem[3] = 4"):
            with self.subTest(line=line):
                with self.assertRaisesRegex(ValueError, "line 2"):
                    parse_program(f"\n{line}")
