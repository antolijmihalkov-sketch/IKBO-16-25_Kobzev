"""Формирование JSON и атомарная запись файла."""

import json
from pathlib import Path
from tempfile import NamedTemporaryFile


def render_document(value):
    """Сформировать JSON в UTF-8."""
    text = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)
    text += "\n"
    return text.encode("utf-8", errors="backslashreplace")


def save(path, data):
    """Заменить выходной файл после успешной записи."""
    with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        draft = Path(temporary.name)
    try:
        draft.write_bytes(data)
        draft.replace(path)
    finally:
        draft.unlink(missing_ok=True)
