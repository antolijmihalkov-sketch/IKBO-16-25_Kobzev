"""Execute instructions in order with separate code and data memory."""

import csv
from collections.abc import Iterable
from typing import TextIO

from src.assembly import Instruction, Operation

ADDRESS_BITS = Operation.STORE.width
MEMORY_SIZE = 1 << ADDRESS_BITS


def validate_address(address: int) -> None:
    """Check that the address identifies a data word."""
    if not 0 <= address < MEMORY_SIZE:
        raise ValueError(f"memory address out of range: {address}")


class Machine:
    """An accumulator and sparse, initially zero-filled data memory."""

    def __init__(self) -> None:
        """Initialize a fresh machine."""
        self.accumulator = 0
        self.memory: dict[int, int] = {}
        self.handlers = {
            Operation.LOAD: self.load,
            Operation.READ: self.read,
            Operation.STORE: self.store,
            Operation.MIN: self.minimum,
        }

    def value_at(self, address: int) -> int:
        """Read a word, returning zero for an untouched address."""
        validate_address(address)
        return self.memory.get(address, 0)

    def load(self, operand: int) -> None:
        """Load a constant into the accumulator."""
        self.accumulator = operand

    def read(self, offset: int) -> None:
        """Read data at the accumulator plus an unsigned offset."""
        self.accumulator = self.value_at(self.accumulator + offset)

    def store(self, address: int) -> None:
        """Store the accumulator at an absolute address."""
        validate_address(address)
        self.memory[address] = self.accumulator

    def minimum(self, address: int) -> None:
        """Replace the accumulator with the smaller of it and mem[address]."""
        self.accumulator = min(self.accumulator, self.value_at(address))

    def execute(self, program: Iterable[Instruction]) -> None:
        """Execute all instructions through the end of code memory."""
        for index, instruction in enumerate(program, start=1):
            handler = self.handlers[instruction.operation]
            try:
                handler(instruction.operand)
            except ValueError as error:
                raise ValueError(f"instruction {index}: {error}") from error

    def write_dump(self, stream: TextIO, start: int, end: int) -> None:
        """Write an inclusive address range as a two-column CSV."""
        validate_address(start)
        validate_address(end)
        if start > end:
            raise ValueError("dump start must not exceed dump end")
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("address", "value"))
        writer.writerows(
            (address, self.value_at(address))
            for address in range(start, end + 1)
        )
