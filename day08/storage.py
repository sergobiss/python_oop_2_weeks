import json
from pathlib import Path

DATA_PATH = Path(__file__).with_name("books.json")


def load_books():
    try:
        text = DATA_PATH.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    books = json.loads(text)
    if not isinstance(books, list):
        raise ValueError("В файле ожидался список книг.")
    return books


def save_books(books):
    temporary = DATA_PATH.with_suffix(".tmp")
    temporary.write_text(json.dumps(books, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(DATA_PATH)
