"""Пользовательские исключения для системы учёта библиотеки."""


class LibraryError(Exception):
    """Базовое исключение всех ошибок библиотеки."""


class ValidationError(LibraryError):
    """Некорректные или пустые входные данные."""


class BookNotFoundError(LibraryError):
    """Книга с указанным кодом не найдена."""


class DuplicateBookError(LibraryError):
    """Книга с таким кодом уже существует в каталоге."""


class BookNotAvailableError(LibraryError):
    """Книга сейчас недоступна (уже выдана читателю)."""


class ReaderNotFoundError(LibraryError):
    """Читатель с указанным номером билета не найден."""


class DuplicateReaderError(LibraryError):
    """Читатель с таким номером билета уже зарегистрирован."""


class ReaderLimitError(LibraryError):
    """Читатель достиг лимита одновременно выданных книг."""


class LoanNotFoundError(LibraryError):
    """Активная выдача для возврата не найдена."""


class StorageError(LibraryError):
    """Ошибка чтения или записи хранилища данных."""
