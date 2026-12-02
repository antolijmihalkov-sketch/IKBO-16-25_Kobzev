"""Проверки команд эмулятора и чтения стартового сценария."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.shell import HEAD_LINES, Shell


class ShellTests(unittest.TestCase):
    """Запускать оболочку с временной VFS и имитацией окна."""

    def setUp(self):
        """Создать VFS, перехватить вывод и событие закрытия."""
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name).resolve()
        self.vfs = self.root / "vfs"
        self.output = []
        self.close_calls = []
        self.shell = Shell(
            self.vfs, "demo> ", self.output.append, self.output.clear,
            self.record_close,
        )

    def record_close(self):
        """Отметить вызов закрытия окна."""
        self.close_calls.append("closed")

    def test_lists_and_changes_directory(self):
        """Показать каталог, перейти в него и вернуться в корень."""
        folder = self.vfs / "sub"
        folder.mkdir()
        (folder / "test.txt").touch()
        self.assertTrue(self.shell.execute("ls"))
        self.assertIn("d sub", self.output)
        self.assertTrue(self.shell.execute("cd sub"))
        self.assertEqual(self.shell.current_dir, folder)
        self.assertTrue(self.shell.execute("ls"))
        self.assertIn("- test.txt", self.output)
        self.assertTrue(self.shell.execute("cd .."))
        self.assertEqual(self.shell.current_dir, self.vfs)

    def test_head_limits_output(self):
        """Открыть файл с пробелами и вывести только первые строки."""
        lines = [f"Строка {index}" for index in range(HEAD_LINES + 3)]
        file_path = self.vfs / "two words.txt"
        file_path.write_text("\n".join(lines), encoding="utf-8")
        command = 'head "two words.txt"'
        self.assertTrue(self.shell.execute(command))
        self.assertEqual(self.output[1:], lines[:HEAD_LINES])

    def test_creates_and_removes_directory(self):
        """Создать и удалить пустую папку, отклонить удаление непустой."""
        folder = self.vfs / "two words"
        self.assertTrue(self.shell.execute('mkdir "two words"'))
        self.assertTrue(folder.is_dir())
        file_path = folder / "keep.txt"
        file_path.touch()
        self.assertFalse(self.shell.execute('rmdir "two words"'))
        self.assertTrue(file_path.is_file())
        file_path.unlink()
        self.assertTrue(self.shell.execute('rmdir "two words"'))
        self.assertFalse(folder.exists())

    def test_keeps_commands_inside_vfs(self):
        """Отклонить выход через абсолютные и относительные пути."""
        outside = self.root / "outside.txt"
        outside.write_text("outside", encoding="utf-8")
        commands = ("cd ..", f'cd "{self.root}"', "head ../outside.txt",
                    "mkdir ../new", "rmdir ..")
        for command in commands:
            with self.subTest(command=command):
                self.assertFalse(self.shell.execute(command))
                self.assertIn("пределы VFS", self.output[-1])
        self.assertEqual(self.shell.current_dir, self.vfs)
        self.assertFalse((self.root / "new").exists())

    def test_reports_command_errors(self):
        """Сообщить об ошибках команды, аргументов и кавычек."""
        for command in ("unknown", "head", 'mkdir "unclosed', "cd missing"):
            with self.subTest(command=command):
                self.assertFalse(self.shell.execute(command))
                self.assertIn("Ошибка:", self.output[-1])

    def test_help_history_and_clear(self):
        """Показать справку и историю, затем очистить вывод."""
        self.assertTrue(self.shell.execute("  "))
        self.assertTrue(self.shell.execute("help"))
        self.assertIn("Доступные команды:", self.output)
        self.assertTrue(self.shell.execute("history"))
        self.assertEqual(self.output[-2:], ["  1  help", "  2  history"])
        self.assertTrue(self.shell.execute("clear"))
        self.assertEqual(self.output, [])

    def test_startup_script_continues_after_error_and_stops_at_exit(self):
        """Пропустить комментарий, выполнить сценарий и обработать exit."""
        script = self.root / "startup.txt"
        script.write_text(
            "# comment\n\nunknown\nmkdir demo\nexit\nmkdir extra\n",
            encoding="utf-8",
        )
        self.shell.run_script(script)
        self.assertIn("(Строка пропущена из-за ошибки)", self.output)
        self.assertTrue((self.vfs / "demo").is_dir())
        self.assertFalse((self.vfs / "extra").exists())
        self.assertEqual(self.close_calls, ["closed"])
