"""Run the assembler from the command line."""

import argparse
import sys
from pathlib import Path

from assembly import parse_program


def assembler_parser(parser: argparse.ArgumentParser) -> None:
    """Add the assembler arguments."""
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--test", action="store_true")


def assemble(args: argparse.Namespace) -> None:
    """Parse the source and show the fields in test mode."""
    program = parse_program(args.source.read_text(encoding="utf-8-sig"))
    if args.test:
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
