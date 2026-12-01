"""Verify the machine's memory and execution behavior."""

import io
import unittest

from src.assembly import parse_program
from src.codec import decode_program, encode
from src.machine import MEMORY_SIZE, Machine
from tests.test_assembly import ROOT


def execute_example(filename: str) -> Machine:
    """Assemble a sample file and execute its decoded instructions."""
    source = (ROOT / "examples" / filename).read_text(encoding="utf-8")
    machine = Machine()
    binary = b"".join(map(encode, parse_program(source)))
    machine.execute(decode_program(binary))
    return machine


class MachineTests(unittest.TestCase):
    """Checks for memory operations and inclusive CSV dumps."""

    def test_copy(self):
        """Copy the source array and retain the original values."""
        machine = execute_example("copy.asm")
        self.assertEqual(list(map(machine.value_at, range(100, 103))),
                         [7, 11, 19])
        self.assertEqual(list(map(machine.value_at, range(200, 203))),
                         [7, 11, 19])

    def test_code_data_separation(self):
        """Allow writes to address zero while executable code is intact."""
        machine = Machine()
        machine.execute(parse_program("acc = 3\nmem[0] = acc\nacc = 8"))
        self.assertEqual(machine.value_at(0), 3)
        self.assertEqual(machine.accumulator, 8)

    def test_empty_memory_and_dump(self):
        """Dump both inclusive endpoints and default to zero."""
        stream = io.StringIO()
        machine = Machine()
        machine.write_dump(stream, 7, 8)
        self.assertEqual(stream.getvalue(), "address,value\n7,0\n8,0\n")

    def test_effective_address_overflow(self):
        """Reject a read that goes one word beyond memory."""
        machine = Machine()
        source = f"acc = {MEMORY_SIZE - 1}\nacc = mem[acc + 1]"
        with self.assertRaisesRegex(ValueError, "instruction 2: memory"):
            machine.execute(parse_program(source))

    def test_invalid_dump_ranges(self):
        """Reject reversed ranges and addresses outside the data memory."""
        for start, end in ((1, 0), (-1, 0), (0, MEMORY_SIZE)):
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    Machine().write_dump(io.StringIO(), start, end)
