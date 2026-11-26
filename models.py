
from dataclasses import dataclass


@dataclass
class Book:
    book_id: int
    isbn: str
    title: str
    author: str
    category: str
    total_copies: int
    available_copies: int

    @property
    def is_available(self):
        return self.available_copies > 0


@dataclass
class Member:
    member_id: int
    name: str
    email: str
    phone: str
    join_date: str


@dataclass
class Transaction:
    transaction_id: int
    book_id: int
    member_id: int
    issue_date: str
    due_date: str
    return_date: str | None
    status: str


# Why are these classes useful?
# Instead of treating every database record as a random collection of values, we'll represent it as a meaningful Python object.