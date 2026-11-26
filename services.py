
import re
from datetime import date, timedelta

from database import DatabaseManager
from models import Book, Member, Transaction


class LibraryService:
    def __init__(self):
        self.db = DatabaseManager()

    # -------------------- VALIDATION --------------------

    @staticmethod
    def validate_text(value, field_name):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} cannot be empty.")
        return value.strip()

    @staticmethod
    def validate_isbn(isbn):
        isbn = isbn.strip().replace("-", "").replace(" ", "")

        if not isbn.isdigit() or len(isbn) not in (10, 13):
            raise ValueError("ISBN must contain 10 or 13 digits.")

        return isbn

    @staticmethod
    def validate_email(email):
        email = email.strip().lower()

        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.match(pattern, email):
            raise ValueError("Enter a valid email address.")

        return email

    @staticmethod
    def validate_phone(phone):
        phone = phone.strip()

        if not phone.isdigit() or len(phone) != 10:
            raise ValueError("Phone number must contain exactly 10 digits.")

        return phone

    @staticmethod
    def validate_copies(total_copies):
        if isinstance(total_copies, bool) or not isinstance(total_copies, int):
            raise ValueError("Copies must be a whole number.")

        if total_copies < 1:
            raise ValueError("At least one copy is required.")

        return total_copies

    # -------------------- BOOK MANAGEMENT --------------------

    def add_book(self, isbn, title, author, category, total_copies):
        isbn = self.validate_isbn(isbn)
        title = self.validate_text(title, "Title")
        author = self.validate_text(author, "Author")
        category = self.validate_text(category, "Category")
        total_copies = self.validate_copies(total_copies)

        query = """
            INSERT INTO books
            (isbn, title, author, category, total_copies, available_copies)
            VALUES (?, ?, ?, ?, ?, ?)
        """

        return self.db.execute_query(
            query,
            (isbn, title, author, category, total_copies, total_copies)
        )

    def get_all_books(self):
        rows = self.db.fetch_all(
            "SELECT * FROM books ORDER BY title"
        )
        return [Book(**dict(row)) for row in rows]

    def search_books(self, keyword):
        keyword = self.validate_text(keyword, "Search keyword")
        pattern = f"%{keyword}%"

        rows = self.db.fetch_all(
            """
            SELECT * FROM books
            WHERE title LIKE ?
               OR author LIKE ?
               OR isbn LIKE ?
               OR category LIKE ?
            ORDER BY title
            """,
            (pattern, pattern, pattern, pattern)
        )

        return [Book(**dict(row)) for row in rows]

    def get_book(self, book_id):
        row = self.db.fetch_one(
            "SELECT * FROM books WHERE book_id = ?",
            (book_id,)
        )

        return Book(**dict(row)) if row else None

    def update_book(
        self, book_id, isbn, title, author, category, total_copies
    ):
        isbn = self.validate_isbn(isbn)
        title = self.validate_text(title, "Title")
        author = self.validate_text(author, "Author")
        category = self.validate_text(category, "Category")
        total_copies = self.validate_copies(total_copies)

        existing = self.get_book(book_id)

        if not existing:
            raise ValueError("Book not found.")

        borrowed_copies = existing.total_copies - existing.available_copies

        if total_copies < borrowed_copies:
            raise ValueError(
                f"Cannot reduce total copies below {borrowed_copies}, "
                "because copies are currently borrowed."
            )

        query = """
            UPDATE books
            SET isbn = ?,
                title = ?,
                author = ?,
                category = ?,
                total_copies = ?,
                available_copies = ?
            WHERE book_id = ?
        """

        available_copies = total_copies - borrowed_copies

        return self.db.execute_query(
            query,
            (
                isbn, title, author, category,
                total_copies, available_copies, book_id
            )
        )

    def delete_book(self, book_id):
        book = self.get_book(book_id)

        if not book:
            raise ValueError("Book not found.")

        history = self.db.fetch_one(
            """
            SELECT COUNT(*) AS count
            FROM transactions
            WHERE book_id = ?
            """,
            (book_id,)
        )

        if history["count"] > 0:
            raise ValueError(
                "This book has transaction history and cannot be deleted."
            )

        return self.db.execute_query(
            "DELETE FROM books WHERE book_id = ?",
            (book_id,)
        )

    # -------------------- MEMBER MANAGEMENT --------------------

    def add_member(self, name, email, phone):
        name = self.validate_text(name, "Name")
        email = self.validate_email(email)
        phone = self.validate_phone(phone)

        join_date = date.today().isoformat()

        query = """
            INSERT INTO members (name, email, phone, join_date)
            VALUES (?, ?, ?, ?)
        """

        return self.db.execute_query(
            query, (name, email, phone, join_date)
        )

    def get_all_members(self):
        rows = self.db.fetch_all(
            "SELECT * FROM members ORDER BY name"
        )

        return [Member(**dict(row)) for row in rows]

    def search_members(self, keyword):
        keyword = self.validate_text(keyword, "Search keyword")
        pattern = f"%{keyword}%"

        rows = self.db.fetch_all(
            """
            SELECT * FROM members
            WHERE name LIKE ?
               OR email LIKE ?
               OR phone LIKE ?
            ORDER BY name
            """,
            (pattern, pattern, pattern)
        )

        return [Member(**dict(row)) for row in rows]

    def get_member(self, member_id):
        row = self.db.fetch_one(
            "SELECT * FROM members WHERE member_id = ?",
            (member_id,)
        )

        return Member(**dict(row)) if row else None

    def update_member(self, member_id, name, email, phone):
        name = self.validate_text(name, "Name")
        email = self.validate_email(email)
        phone = self.validate_phone(phone)

        if not self.get_member(member_id):
            raise ValueError("Member not found.")

        query = """
            UPDATE members
            SET name = ?, email = ?, phone = ?
            WHERE member_id = ?
        """

        return self.db.execute_query(
            query, (name, email, phone, member_id)
        )

    def delete_member(self, member_id):
        member = self.get_member(member_id)

        if not member:
            raise ValueError("Member not found.")

        history = self.db.fetch_one(
            """
            SELECT COUNT(*) AS count
            FROM transactions
            WHERE member_id = ?
            """,
            (member_id,)
        )

        if history["count"] > 0:
            raise ValueError(
                "This member has transaction history and cannot be deleted."
            )

        return self.db.execute_query(
            "DELETE FROM members WHERE member_id = ?",
            (member_id,)
        )

    # -------------------- ISSUE MANAGEMENT --------------------

    def issue_book(self, book_id, member_id, loan_days=14):
        if isinstance(loan_days, bool) or not isinstance(loan_days, int):
            raise ValueError("Loan period must be a whole number.")

        if loan_days < 1 or loan_days > 90:
            raise ValueError("Loan period must be between 1 and 90 days.")

        book = self.get_book(book_id)
        member = self.get_member(member_id)

        if not book:
            raise ValueError("Book not found.")

        if not member:
            raise ValueError("Member not found.")

        if book.available_copies < 1:
            raise ValueError("No copies of this book are available.")

        # Prevent a member from borrowing the same title twice
        # while an existing loan is still active.
        active_loan = self.db.fetch_one(
            """
            SELECT transaction_id
            FROM transactions
            WHERE book_id = ?
              AND member_id = ?
              AND status = 'Issued'
            """,
            (book_id, member_id)
        )

        if active_loan:
            raise ValueError(
                "This member already has an active loan for this book."
            )

        issue_date = date.today()
        due_date = issue_date + timedelta(days=loan_days)

        query = """
            INSERT INTO transactions
            (book_id, member_id, issue_date, due_date, status)
            VALUES (?, ?, ?, ?, 'Issued')
        """

        # Atomically create the loan and decrement available stock.
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                UPDATE books
                SET available_copies = available_copies - 1
                WHERE book_id = ? AND available_copies > 0
                """,
                (book_id,)
            )

            if cursor.rowcount != 1:
                raise ValueError("Book is no longer available.")

            cursor = conn.execute(
                query,
                (
                    book_id,
                    member_id,
                    issue_date.isoformat(),
                    due_date.isoformat()
                )
            )

            return cursor.lastrowid

    # -------------------- RETURN MANAGEMENT --------------------

    def return_book(self, transaction_id):
        transaction = self.db.fetch_one(
            """
            SELECT * FROM transactions
            WHERE transaction_id = ?
            """,
            (transaction_id,)
        )

        if not transaction:
            raise ValueError("Transaction not found.")

        if transaction["status"] == "Returned":
            raise ValueError("This book has already been returned.")

        return_date = date.today().isoformat()

        # Update loan and inventory in the same transaction.
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                UPDATE transactions
                SET return_date = ?, status = 'Returned'
                WHERE transaction_id = ? AND status = 'Issued'
                """,
                (return_date, transaction_id)
            )

            if cursor.rowcount != 1:
                raise ValueError("Transaction is no longer active.")

            cursor = conn.execute(
                """
                UPDATE books
                SET available_copies = available_copies + 1
                WHERE book_id = ?
                  AND available_copies < total_copies
                """,
                (transaction["book_id"],)
            )

            if cursor.rowcount != 1:
                raise ValueError(
                    "Could not update book inventory. "
                    "Please contact the administrator."
                )

    # -------------------- TRANSACTION RECORDS --------------------

    def get_all_transactions(self):
        rows = self.db.fetch_all(
            """
            SELECT
                t.transaction_id,
                t.book_id,
                t.member_id,
                b.title AS book_title,
                b.isbn,
                m.name AS member_name,
                m.email AS member_email,
                t.issue_date,
                t.due_date,
                t.return_date,
                t.status
            FROM transactions t
            JOIN books b ON t.book_id = b.book_id
            JOIN members m ON t.member_id = m.member_id
            ORDER BY t.transaction_id DESC
            """
        )

        return [dict(row) for row in rows]

    def get_active_transactions(self):
        rows = self.db.fetch_all(
            """
            SELECT
                t.transaction_id,
                t.book_id,
                t.member_id,
                b.title AS book_title,
                m.name AS member_name,
                t.issue_date,
                t.due_date,
                t.status
            FROM transactions t
            JOIN books b ON t.book_id = b.book_id
            JOIN members m ON t.member_id = m.member_id
            WHERE t.status = 'Issued'
            ORDER BY t.due_date
            """
        )

        return [dict(row) for row in rows]

    def get_overdue_transactions(self):
        rows = self.db.fetch_all(
            """
            SELECT
                t.transaction_id,
                b.title AS book_title,
                b.isbn,
                m.name AS member_name,
                m.email AS member_email,
                t.issue_date,
                t.due_date,
                t.status
            FROM transactions t
            JOIN books b ON t.book_id = b.book_id
            JOIN members m ON t.member_id = m.member_id
            WHERE t.status = 'Issued'
              AND t.due_date < ?
            ORDER BY t.due_date
            """,
            (date.today().isoformat(),)
        )

        return [dict(row) for row in rows]

    # -------------------- DASHBOARD --------------------

    def get_dashboard_stats(self):
        books = self.db.fetch_one(
            """
            SELECT
                COALESCE(SUM(total_copies), 0) AS total,
                COALESCE(SUM(available_copies), 0) AS available
            FROM books
            """
        )

        members = self.db.fetch_one(
            "SELECT COUNT(*) AS total FROM members"
        )

        issued = self.db.fetch_one(
            """
            SELECT COUNT(*) AS total
            FROM transactions
            WHERE status = 'Issued'
            """
        )

        overdue = self.db.fetch_one(
            """
            SELECT COUNT(*) AS total
            FROM transactions
            WHERE status = 'Issued' AND due_date < ?
            """,
            (date.today().isoformat(),)
        )

        return {
            "total_books": books["total"],
            "available_books": books["available"],
            "borrowed_books": books["total"] - books["available"],
            "total_members": members["total"],
            "active_loans": issued["total"],
            "overdue_loans": overdue["total"]
        }
