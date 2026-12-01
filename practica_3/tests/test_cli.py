"""Check the assembler and interpreter as independent CLI processes."""

import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from test_assembly import ROOT
from test_codec import REFERENCE

CLI = [sys.executable, "-B", str(ROOT / "src" / "cli.py")]


def invoke(*arguments: str) -> subprocess.CompletedProcess:
    """Run the CLI and capture both output streams."""
    return subprocess.run(
        [*CLI, *arguments],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        check=False,
    )


class CliTests(unittest.TestCase):
    """Checks for exact output and actionable failures."""

    def setUp(self):
        """Create paths for disposable machine code and dumps."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.directory = Path(folder.name)
        self.binary = self.directory / "nested" / "program.bin"
        self.dump = self.directory / "nested" / "memory.csv"

    def assemble_file(self, example: str, *flags: str):
        """Assemble a checked-in source file."""
        source = ROOT / "examples" / example
        return invoke(
            "assemble", "--source", str(source), "--output", str(self.binary),
            *flags,
        )

    def run_range(self, start: int, end: int):
        """Execute the assembled program with the selected dump interval."""
        return invoke(
            "run", "--binary", str(self.binary), "--dump", str(self.dump),
            "--start", str(start), "--end", str(end),
        )

    def test_reference_output(self):
        """Print the reference bytes and create the identical binary."""
        result = self.assemble_file("spec.asm", "--test")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.binary.read_bytes(), REFERENCE)
        self.assertEqual(
            result.stdout.splitlines(),
            [
                "0xF8, 0x6E, 0x00, 0x00", "0x5A, 0x04, 0x00, 0x00",
                "0x8F, 0x25, 0x00, 0x00", "0x9D, 0x37, 0x00, 0x00",
                "Size: 16 bytes",
            ],
        )

    def test_intermediate_representation(self):
        """Expose the reference A and B pairs through the final CLI."""
        result = self.assemble_file("spec.asm", "--ir")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            ["A=24, B=887", "A=26, B=34", "A=15, B=300", "A=29, B=444",
             "Size: 16 bytes"],
        )

    def test_vectors(self):
        """Assemble and execute all three inputs, checking both vectors."""
        cases = (
            ([0, 1, 42, 100, 188, 189, 190, 191],
             [0, 1, 42, 100, 188, 189, 190, 191]),
            ([192, 193, 200, 255, 256, 1000, 65535, 16777215], [191] * 8),
            ([191, 7, 210, 190, 999, 0, 191, 42],
             [191, 7, 191, 190, 191, 0, 191, 42]),
        )
        for index, (original, expected) in enumerate(cases, start=1):
            with self.subTest(example=index):
                assembly = self.assemble_file(f"vector-{index}.asm")
                self.assertEqual(assembly.returncode, 0, assembly.stderr)
                result = self.run_range(100, 207)
                self.assertEqual(result.returncode, 0, result.stderr)
                with self.dump.open(encoding="utf-8", newline="") as stream:
                    cells = {
                        int(row["address"]): int(row["value"])
                        for row in csv.DictReader(stream)
                    }
                self.assertEqual([cells[i] for i in range(100, 108)], original)
                self.assertEqual([cells[i] for i in range(200, 208)], expected)

    def test_bad_binary_leaves_output_intact(self):
        """Keep an existing dump when binary validation fails."""
        self.binary.parent.mkdir()
        self.binary.write_bytes(b"\x1a")
        self.dump.write_text("existing", encoding="utf-8")
        result = self.run_range(0, 0)
        self.assertEqual(result.returncode, 1)
        self.assertIn("binary length", result.stderr)
        self.assertEqual(self.dump.read_text(encoding="utf-8"), "existing")

    def test_input_path_cannot_be_overwritten(self):
        """Reject an output path that equals the source."""
        source = self.directory / "program.asm"
        source.write_text("acc = 1", encoding="utf-8")
        result = invoke(
            "assemble", "--source", str(source), "--output", str(source),
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(source.read_text(encoding="utf-8"), "acc = 1")
