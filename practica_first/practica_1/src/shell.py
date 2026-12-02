"""Команды эмулятора и работа внутри заданной папки VFS."""

from itertools import islice
from pathlib import Path


HEAD_LINES = 10
HELP = (
    "Доступные команды:",
    "  ls           - список файлов и папок",
    "  cd <путь>    - переход в папку (cd .. - назад, cd без пути - в корень)",
    "  head <файл>  - первые 10 строк файла",
    "  history      - история команд",
    "  clear        - очистить экран",
    "  mkdir <имя>  - создать папку",
    "  rmdir <имя>  - удалить пустую папку",
    "  help         - справка",
    "  exit         - выход",
)


def parse_input(text):
    """Разделить аргументы по пробелам с учётом двойных кавычек."""
    args = []
    current = []
    quoted = False
    for char in text:
        if char == '"':
            quoted = not quoted
        elif char.isspace() and not quoted:
            if current:
                args.append("".join(current))
                current.clear()
        else:
            current.append(char)
    if quoted:
        raise ValueError("незакрытые двойные кавычки")
    if current:
        args.append("".join(current))
    return args


class Shell:
    """Хранит состояние VFS и выполняет команды оболочки."""

    def __init__(self, vfs_path, prompt, write, clear, close):
        """Подготовить VFS и связать команды с обработчиками."""
        self.vfs = Path(vfs_path).resolve()
        self.vfs.mkdir(parents=True, exist_ok=True)
        self.current_dir = self.vfs
        self.prompt = prompt
        self.write = write
        self.clear = clear
        self.close = close
        self.history = []
        self.closed = False
        self.commands = {
            "ls": self.list_dir,
            "cd": self.change_dir,
            "head": self.head,
            "history": self.show_history,
            "clear": self.clear_output,
            "mkdir": self.make_dir,
            "rmdir": self.remove_dir,
            "exit": self.exit_shell,
            "help": self.help,
        }

    def execute(self, raw_input):
        """Выполнить одну команду и вернуть признак успеха."""
        if not raw_input.strip():
            return True
        self.history.append(raw_input)
        self.write(f"{self.prompt}{raw_input}")
        try:
            args = parse_input(raw_input)
            if args:
                self.dispatch(args[0], args[1:])
        except (ValueError, OSError, RuntimeError) as error:
            self.write(f"Ошибка: {error}")
            return False
        return True

    def dispatch(self, command, args):
        """Найти обработчик и передать ему аргументы."""
        handler = self.commands.get(command)
        if handler is None:
            raise ValueError(f"команда {command!r} не найдена.")
        handler(args)

    def resolve_path(self, name):
        """Разрешить путь и убедиться, что он внутри VFS."""
        target = (self.current_dir / name).resolve()
        if not target.is_relative_to(self.vfs):
            raise ValueError("нельзя выйти за пределы VFS")
        return target

    def require_path(self, args, item):
        """Проверить наличие аргумента и разрешить его путь."""
        if not args:
            raise ValueError(f"укажите имя {item}.")
        return self.resolve_path(args[0])

    def list_dir(self, args):
        """Показать имена текущей папки с отметками типа."""
        entries = list(self.current_dir.iterdir())
        if not entries:
            self.write("(папка пуста)")
        for path in entries:
            prefix = "d " if path.is_dir() else "- "
            self.write(f"{prefix}{path.name}")

    def change_dir(self, args):
        """Перейти в указанную папку, а без аргумента — в корень."""
        target = self.resolve_path(args[0]) if args else self.vfs
        if not target.is_dir():
            raise ValueError(f"папка {args[0]!r} не найдена.")
        self.current_dir = target

    def head(self, args):
        """Показать первые десять строк файла."""
        path = self.require_path(args, "файла")
        if not path.is_file():
            raise ValueError(f"файл {args[0]!r} не найден.")
        with path.open(encoding="utf-8") as source:
            for line in islice(source, HEAD_LINES):
                self.write(line.rstrip())

    def show_history(self, args):
        """Показать команды в порядке ввода."""
        for number, command in enumerate(self.history, start=1):
            self.write(f"  {number}  {command}")

    def clear_output(self, args):
        """Очистить область вывода."""
        self.clear()

    def make_dir(self, args):
        """Создать папку внутри VFS."""
        target = self.require_path(args, "папки")
        try:
            target.mkdir()
        except FileExistsError as error:
            raise ValueError("папка уже существует.") from error
        self.write(f"Папка {args[0]!r} создана.")

    def remove_dir(self, args):
        """Удалить пустую папку внутри VFS."""
        target = self.require_path(args, "папки")
        if target == self.vfs or target == self.current_dir:
            raise ValueError("нельзя удалить корень VFS или текущую папку.")
        if not target.is_dir():
            raise ValueError("папка не найдена.")
        try:
            target.rmdir()
        except OSError as error:
            raise ValueError("папка не пуста или нет прав.") from error
        self.write(f"Папка {args[0]!r} удалена.")

    def help(self, args):
        """Показать доступные команды."""
        for line in HELP:
            self.write(line)

    def exit_shell(self, args):
        """Завершить сценарий и закрыть оболочку."""
        self.closed = True
        self.close()

    def run_script(self, script_path):
        """Выполнить сценарий из текстового файла, пропуская комментарии."""
        self.write(f"--- Выполнение стартового скрипта: {script_path} ---")
        try:
            with script_path.open(encoding="utf-8-sig") as source:
                for line in source:
                    command = line.strip()
                    if not command or command.startswith("#"):
                        continue
                    if not self.execute(command):
                        self.write("(Строка пропущена из-за ошибки)")
                    if self.closed:
                        break
        except (OSError, UnicodeError) as error:
            self.write(f"Ошибка чтения скрипта: {error}")
        self.write("--- Скрипт завершен ---")
