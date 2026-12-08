"""Переносит список книг дня 8 в формат дня 9, сохраняя исходник."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "day08" / "books.json"
DESTINATION = HERE / "my_library.json"

books = json.loads(SOURCE.read_text(encoding="utf-8"))
payload = {
    "books": books,
    "readers": [{"card": "r1", "name": "Аня"}, {"card": "r2", "name": "Илья"}],
    "loans": [],
}

try:
    with DESTINATION.open("x", encoding="utf-8") as target:
        json.dump(payload, target, ensure_ascii=False, indent=2)
except FileExistsError:
    raise SystemExit("my_library.json уже есть. Существующие данные сохранены.")

print("Создан my_library.json. Запустите python main.py my_library.json.")
