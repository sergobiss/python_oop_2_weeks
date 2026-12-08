class Book:
    def __init__(self, code, title, author):
        self.code = code
        self.title = title
        self.author = author


class Reader:
    def __init__(self, card, name):
        self.card = card
        self.name = name


class Loan:
    def __init__(self, book_code, reader_card, issued_on, due_on, returned_on=None):
        self.book_code = book_code
        self.reader_card = reader_card
        self.issued_on = issued_on
        self.due_on = due_on
        self.returned_on = returned_on


def is_active(loan):
    return loan.returned_on is None
