"""Run the assembler from the command line."""

import argparse
import sys
from pathlib import Path

from assembly import parse_program
from codec import encode


def assembler_parser(parser: argparse.ArgumentParser) -> None:
    """Add the assembler arguments."""
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--test", action="store_true", help="print encoded bytes")
    modes.add_argument("--ir", action="store_true", help="print fields A and B")


def assemble(args: argparse.Namespace) -> None:
    """Assemble the source and optionally show the fields or bytes."""
    program = parse_program(args.source.read_text(encoding="utf-8-sig"))
    if args.source.resolve() == args.output.resolve():
        raise ValueError("source and output must use different paths")
    chunks = [encode(instruction) for instruction in program]
    binary = b"".join(chunks)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(binary)
    if args.test:
        for chunk in chunks:
            print(", ".join(f"0x{byte:02X}" for byte in chunk))
    print(f"Size: {len(binary)} bytes")
    if args.ir:
        for instruction in program:
            print(f"A={instruction.operation.opcode}, B={instruction.operand}")


def main() -> int:
    """Dispatch the command and report file or program errors."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    assembler_parser(commands.add_parser("assemble"))
    args = parser.parse_args()
    try:
        assemble(args)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
