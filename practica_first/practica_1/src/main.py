"""Настройка и запуск графического эмулятора Tkinter."""

import argparse
from pathlib import Path
import tkinter as tk

from .shell import Shell


CONSOLE_START = "1.0"
STARTUP_DELAY_MS = 500
DEFAULT_PROMPT = "user@host:~$ "


class EmulatorApp:
    """Показывает вывод оболочки и передаёт ей введённые команды."""

    def __init__(self, root, vfs_path, prompt, script_path):
        """Настроить окно, оболочку и запуск сценария."""
        self.root = root
        self.prompt = prompt
        self.script_path = script_path
        root.title(f"VFS: {vfs_path.name}")
        root.geometry("600x400")
        self._build_widgets()
        self.shell = Shell(
            vfs_path, prompt, self.write, self.clear, root.quit
        )
        if script_path:
            root.after(STARTUP_DELAY_MS, self.run_startup_script)

    def _build_widgets(self):
        """Создать консоль, приглашение, поле ввода и кнопку."""
        self.output = tk.Text(
            self.root, height=15, width=70, state=tk.DISABLED
        )
        self.output.pack(pady=10, padx=10)
        input_frame = tk.Frame(self.root)
        input_frame.pack(fill=tk.X, padx=10)
        tk.Label(input_frame, text=self.prompt).pack(side=tk.LEFT)
        self.entry = tk.Entry(input_frame)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.entry.bind("<Return>", self.execute_from_gui)
        tk.Button(
            self.root, text="Выполнить", command=self.execute_from_gui
        ).pack(pady=5)

    def write(self, text):
        """Добавить строку в окно и прокрутить к концу."""
        self.output.config(state=tk.NORMAL)
        self.output.insert(tk.END, text + "\n")
        self.output.see(tk.END)
        self.output.config(state=tk.DISABLED)

    def clear(self):
        """Очистить окно вывода."""
        self.output.config(state=tk.NORMAL)
        self.output.delete(CONSOLE_START, tk.END)
        self.output.config(state=tk.DISABLED)

    def execute_from_gui(self, event=None):
        """Выполнить команду по кнопке или клавише Enter."""
        command = self.entry.get().strip()
        self.entry.delete(0, tk.END)
        self.shell.execute(command)

    def run_startup_script(self):
        """Передать оболочке сценарий из --script."""
        self.shell.run_script(self.script_path)


def main(argv=None):
    """Прочитать аргументы и открыть окно эмулятора."""
    parser = argparse.ArgumentParser(description="Эмулятор оболочки ОС")
    parser.add_argument("--vfs", required=True, type=Path, help="Папка VFS")
    parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="Приглашение")
    parser.add_argument("--script", type=Path, help="Стартовый сценарий")
    args = parser.parse_args(argv)
    if not args.vfs.exists():
        print(f"Папка VFS {str(args.vfs)!r} отсутствует. Создаю пустую.")
    if args.vfs.exists() and not args.vfs.is_dir():
        parser.error("--vfs должен указывать на папку")
    print("=== ОТЛАДОЧНЫЙ ВЫВОД ПАРАМЕТРОВ ===")
    print(f"Путь к VFS: {args.vfs}")
    print(f"Приглашение: {args.prompt}")
    print(f"Стартовый скрипт: {args.script}")
    print("===================================")
    root = tk.Tk()
    EmulatorApp(root, args.vfs, args.prompt, args.script)
    root.mainloop()
