"""Encode and decode the four-byte machine instructions."""

from collections.abc import Iterator

from src.assembly import Instruction, Operation

INSTRUCTION_BYTES = 4
OPCODE_BITS = 5
OPCODE_MASK = (1 << OPCODE_BITS) - 1
OPERATIONS = {operation.opcode: operation for operation in Operation}


def encode(instruction: Instruction) -> bytes:
    """Pack A and B in a little-endian word."""
    word = (instruction.operand << OPCODE_BITS) | instruction.operation.opcode
    return word.to_bytes(INSTRUCTION_BYTES, "little")


def decode_program(binary: bytes) -> Iterator[Instruction]:
    """Decode instructions, checking length, opcode and reserved bits."""
    if len(binary) % INSTRUCTION_BYTES:
        raise ValueError("binary length must be a multiple of four bytes")
    for offset in range(0, len(binary), INSTRUCTION_BYTES):
        chunk = binary[offset:offset + INSTRUCTION_BYTES]
        word = int.from_bytes(chunk, "little")
        opcode = word & OPCODE_MASK
        operation = OPERATIONS.get(opcode)
        if operation is None:
            raise ValueError(f"byte {offset}: unknown opcode {opcode}")
        operand = word >> OPCODE_BITS
        if operand >> operation.width:
            raise ValueError(f"byte {offset}: nonzero reserved bits")
        yield Instruction(operation, operand)
