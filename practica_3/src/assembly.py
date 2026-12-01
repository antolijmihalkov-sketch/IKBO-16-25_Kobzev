"""Parse the algebraic assembly language into instruction fields."""

import re
from dataclasses import dataclass
from enum import Enum


class Operation(Enum):
    """Machine opcodes and operand widths."""

    LOAD = (24, 24)
    READ = (26, 6)
    STORE = (15, 22)
    MIN = (29, 22)

    def __init__(self, opcode: int, width: int) -> None:
        """Save the opcode and field width."""
        self.opcode = opcode
        self.width = width


@dataclass(frozen=True)
class Instruction:
    """An operation and its unsigned B field."""

    operation: Operation
    operand: int

    def __post_init__(self) -> None:
        """Reject operands that do not fit their field."""
        if not 0 <= self.operand < (1 << self.operation.width):
            name = self.operation.name
            raise ValueError(f"{name}: expected {self.operation.width}-bit B")


NUMBER = r"([0-9]+)"
PATTERNS = {
    Operation.LOAD: re.compile(rf"acc\s*=\s*{NUMBER}"),
    Operation.READ: re.compile(
        rf"acc\s*=\s*mem\s*\[\s*acc\s*\+\s*{NUMBER}\s*\]"
    ),
    Operation.STORE: re.compile(rf"mem\s*\[\s*{NUMBER}\s*\]\s*=\s*acc"),
    Operation.MIN: re.compile(
        rf"acc\s*=\s*min\s*\(\s*acc\s*,\s*mem\s*\[\s*{NUMBER}\s*\]\s*\)"
    ),
}


def parse_instruction(line: str) -> Instruction:
    """Parse one uncommented instruction."""
    for operation, pattern in PATTERNS.items():
        match = pattern.fullmatch(line)
        if match:
            return Instruction(operation, int(match[1]))
    raise ValueError("invalid instruction syntax")


def parse_program(source: str) -> list[Instruction]:
    """Parse a source file, reporting errors with line numbers."""
    program = []
    for line_number, raw in enumerate(source.splitlines(), start=1):
        line = raw.partition("#")[0].strip()
        if line:
            try:
                program.append(parse_instruction(line))
            except ValueError as error:
                raise ValueError(f"line {line_number}: {error}") from error
    return program
