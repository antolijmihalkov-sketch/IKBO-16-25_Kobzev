"""Assemble and execute variant 13 programs."""

import argparse
import sys
from pathlib import Path

from src.assembly import parse_program
from src.codec import decode_program, encode
from src.machine import Machine, validate_address


def assembler_parser(parser: argparse.ArgumentParser) -> None:
    """Add the assembler arguments and handler."""
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--test", action="store_true", help="print bytes")
    modes.add_argument("--ir", action="store_true", help="print fields A and B")
    parser.set_defaults(handler=assemble)


def interpreter_parser(parser: argparse.ArgumentParser) -> None:
    """Add the interpreter arguments and handler."""
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--dump", required=True, type=Path)
    parser.add_argument("--start", required=True, type=int)
    parser.add_argument("--end", required=True, type=int)
    parser.set_defaults(handler=run)


def prepare_output(source: Path, destination: Path) -> None:
    """Check the input and output paths and create the output directory."""
    if source.resolve() == destination.resolve():
        raise ValueError("input and output must use different paths")
    if destination.exists() and source.samefile(destination):
        raise ValueError("input and output must use different files")
    destination.parent.mkdir(parents=True, exist_ok=True)


def assemble(args: argparse.Namespace) -> None:
    """Assemble the source and optionally show the fields or bytes."""
    program = parse_program(args.source.read_text(encoding="utf-8-sig"))
    chunks = [encode(instruction) for instruction in program]
    binary = b"".join(chunks)
    prepare_output(args.source, args.output)
    args.output.write_bytes(binary)
    if args.ir:
        for instruction in program:
            print(f"A={instruction.operation.opcode}, B={instruction.operand}")
    if args.test:
        for chunk in chunks:
            print(", ".join(f"0x{byte:02X}" for byte in chunk))
    print(f"Size: {len(binary)} bytes")


def run(args: argparse.Namespace) -> None:
    """Execute a binary program and write an inclusive CSV memory dump."""
    validate_address(args.start)
    validate_address(args.end)
    if args.start > args.end:
        raise ValueError("dump start must not exceed dump end")
    machine = Machine()
    machine.execute(decode_program(args.binary.read_bytes()))
    prepare_output(args.binary, args.dump)
    with args.dump.open("w", encoding="utf-8", newline="") as stream:
        machine.write_dump(stream, args.start, args.end)


def main() -> int:
    """Dispatch the command and report file or program errors."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    assembler_parser(commands.add_parser("assemble"))
    interpreter_parser(commands.add_parser("run"))
    args = parser.parse_args()
    try:
        args.handler(args)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
