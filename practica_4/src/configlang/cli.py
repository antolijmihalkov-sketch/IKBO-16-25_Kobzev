"""Чтение stdin и сохранение JSON по пути из командной строки."""

import argparse
from pathlib import Path
import sys

from .evaluate import evaluate
from .json_output import render_document, save


def main(argv=None):
    """Преобразовать конфигурацию и вернуть код завершения."""
    parser = argparse.ArgumentParser(
        description="Преобразование учебной конфигурации в JSON"
    )
    parser.add_argument(
        "--output", type=Path, required=True, help="путь к файлу JSON"
    )
    args = parser.parse_args(argv)
    try:
        source = sys.stdin.buffer.read().decode("utf-8-sig")
        save(args.output, render_document(evaluate(source)))
    except (ValueError, OSError, RecursionError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0
