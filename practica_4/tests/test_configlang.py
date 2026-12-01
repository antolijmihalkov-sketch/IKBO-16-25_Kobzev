"""Проверки синтаксиса, вычислений и консольного запуска."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from src.configlang.evaluate import evaluate


PROJECT = Path(__file__).resolve().parents[1]


class LanguageTests(unittest.TestCase):
    """Проверки правил учебного конфигурационного языка."""

    def test_numeric_literals(self):
        """Разобрать целые, дробные и экспоненциальные числа."""
        cases = {
            "0": 0,
            "-7": -7,
            "003": 3,
            "4.": 4.0,
            ".5": 0.5,
            "-.5": -0.5,
            "2e+3": 2000.0,
            "-1.5E-2": -0.015,
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(evaluate(source), expected)

    def test_strings_and_nested_dictionaries(self):
        """Сохранить вложенность, экранирование и пустые значения."""
        source = (
            r'[outer => [name => @"Метка \"А\"\n", _empty => []], var => @"",]'
        )
        expected = {"outer": {"name": 'Метка "А"\n', "_empty": {}}, "var": ""}
        self.assertEqual(evaluate(source), expected)

    def test_postfix_operations_and_nested_expression(self):
        """Вычислить все операции с константами и вложенностью."""
        source = "var x = 7 var y = ?{x 3 +} ?{y ?{3 2 *} - 3 mod()}"
        self.assertEqual(evaluate(source), 1)
        self.assertEqual(evaluate("?{-5 3 mod()}"), 1)

    def test_dictionary_and_string_constants(self):
        """Использовать константы со строками и словарями."""
        source = (
            'var name = @"Класс" var room = [name => ?{name}] [room => ?{room}]'
        )
        self.assertEqual(evaluate(source), {"room": {"name": "Класс"}})
        self.assertEqual(evaluate("?{[number => ?{2 3 +}]}"), {"number": 5})

    def test_syntax_errors_have_locations(self):
        """Сообщить координаты ошибок в разных конструкциях."""
        cases = (
            "", "[Name => 2]", "[name1 => 2]", "[a = 2]", "[a => 2 b => 3]",
            "[a => 2,,]", "1e-", "+2", "?{}", '@"unfinished', "[a => [b => 1]",
            "1 2",
        )
        for source in cases:
            with self.subTest(source=source), self.assertRaisesRegex(
                ValueError, r"строка \d+, столбец \d+: синтаксическая ошибка"
            ):
                evaluate(source)

    def test_reports_position_inside_dictionary(self):
        """Указать столбец неверного разделителя внутри словаря."""
        with self.assertRaisesRegex(ValueError, "строка 2, столбец 8"):
            evaluate("[\n  name = 2\n]\n")

    def test_evaluation_errors(self):
        """Отклонить неверные объявления, операнды и результаты."""
        cases = {
            "?{missing}": "ещё не объявлена",
            "var x = 1 var x = 2 ?{x}": "уже объявлена",
            "[x => 1, x => 2]": "уже задан",
            "?{1 +}": "два операнда",
            "?{1 2}": "ровно одно",
            "?{1 0 mod()}": "на ноль",
            '?{@"x" 1 +}': "только числа",
            "1e500": "за диапазон",
        }
        for source, message in cases.items():
            with self.subTest(source=source):
                with self.assertRaisesRegex(ValueError, message):
                    evaluate(source)


class CliTests(unittest.TestCase):
    """Проверки пользовательской точки входа."""

    def run_cli(self, source, output):
        """Передать исходный текст через stdin отдельному процессу."""
        entry_point = PROJECT / "src" / "main.py"
        command = [
            sys.executable, "-B", str(entry_point), "--output", str(output)
        ]
        return subprocess.run(
            command, input=source, capture_output=True, check=False,
        )

    def test_examples(self):
        """Проверить JSON из трёх предметных областей."""
        expected = {
            "server": {
                "host": "localhost",
                "port": 8081,
                "limits": {"workers": 4, "requests": 400},
            },
            "greenhouse": {
                "zone": "Теплица № 2",
                "sensors": {"temperature": 24.0, "humidity": 65.0},
                "alarm": {"threshold": 27.5},
            },
            "library": {
                "room": "Читальный зал",
                "statistics": {"available": 3, "incomplete_shelf": 2},
            },
        }
        with TemporaryDirectory() as directory:
            for name, value in expected.items():
                with self.subTest(name=name):
                    example = PROJECT / "examples" / f"{name}.conf"
                    output = Path(directory) / f"{name} output.json"
                    result = self.run_cli(example.read_bytes(), output)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout, b"")
                    actual = json.loads(output.read_text(encoding="utf-8"))
                    self.assertEqual(actual, value)

    def test_bom_and_root_scalar(self):
        """Принять BOM и записать строку в корне JSON."""
        with TemporaryDirectory() as directory:
            output = Path(directory) / "root.json"
            result = self.run_cli('\ufeff@"Текст"'.encode("utf-8"), output)
            self.assertEqual(result.returncode, 0, result.stderr)
            actual = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(actual, "Текст")

    def test_invalid_source_preserves_previous_output(self):
        """Сохранить прежний выходной файл при ошибке преобразования."""
        with TemporaryDirectory() as directory:
            output = Path(directory) / "output.json"
            output.write_bytes(b'{"old": true}')
            result = self.run_cli(b"[x => ?{1 +}]", output)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertTrue(result.stderr)
            self.assertEqual(output.read_bytes(), b'{"old": true}')

    def test_output_path_must_be_writable(self):
        """Завершиться с ошибкой, если родительской папки нет."""
        with TemporaryDirectory() as directory:
            output = Path(directory) / "missing" / "output.json"
            result = self.run_cli(b"1", output)
            self.assertEqual(result.returncode, 1)
            self.assertTrue(result.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
