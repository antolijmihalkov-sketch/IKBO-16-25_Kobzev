"""Verify the minimum operation and its memory result."""

import unittest

from tests.test_machine import execute_example


class AluTests(unittest.TestCase):
    """Checks for both operand orders."""

    def test_minimum_and_store(self):
        """Store both results while preserving the original operand."""
        machine = execute_example("min.asm")
        self.assertEqual(machine.value_at(200), 191)
        self.assertEqual(machine.value_at(201), 100)
        self.assertEqual(machine.value_at(100), 191)
        self.assertEqual(machine.accumulator, 100)
