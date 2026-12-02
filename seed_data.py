"""
Seed realistic records for the Library Management System.
Run from the project root:
    python seed_data.py

The script is safe to rerun: books and members use their unique ISBN/email,
and transactions are checked before insertion.
"""
import sqlite3
from pathlib import Path
from datetime import date, timedelta

DB_PATH = Path(__file__).resolve().parent / "library.db"

BOOKS = [
    ("9780132350884", "Clean Code", "Robert C. Martin", "Software Engineering", 4),
    ("9780201633610", "Design Patterns", "Erich Gamma", "Software Engineering", 3),
    ("9780134494166", "The Pragmatic Programmer", "David Thomas", "Software Engineering", 3),
    ("9780135957059", "The Clean Coder", "Robert C. Martin", "Software Engineering", 2),
    ("9781492052203", "Fluent Python", "Luciano Ramalho", "Programming", 3),
    ("9781617294433", "Flask Web Development", "Miguel Grinberg", "Web Development", 2),
    ("9781098104030", "Learning SQL", "Alan Beaulieu", "Database Systems", 3),
    ("9781491957660", "Python for Data Analysis", "Wes McKinney", "Data Science", 3),
    ("9781492032649", "Hands-On Machine Learning", "Aurélien Géron", "Artificial Intelligence", 2),
    ("9780262035613", "Deep Learning", "Ian Goodfellow", "Artificial Intelligence", 2),
    ("9780134853987", "Introduction to Algorithms", "Thomas H. Cormen", "Computer Science", 2),
    ("9780134685991", "Effective Java", "Joshua Bloch", "Programming", 2),
    ("9780135166307", "Computer Networking: A Top-Down Approach", "James Kurose", "Networking", 2),
    ("9780321125217", "The Elements of Statistical Learning", "Trevor Hastie", "Statistics", 2),
    ("9780062315007", "The Alchemist", "Paulo Coelho", "Fiction", 4),
    ("9780140449136", "The Odyssey", "Homer", "Literature", 2),
    ("9780743273565", "The Great Gatsby", "F. Scott Fitzgerald", "Fiction", 3),
    ("9780143127741", "Sapiens", "Yuval Noah Harari", "History", 3),
    ("9780393356182", "Thinking, Fast and Slow", "Daniel Kahneman", "Psychology", 2),
    ("9780066620992", "Good to Great", "Jim Collins", "Business", 2),
    ("9781501124020", "Atomic Habits", "James Clear", "Personal Development", 3),
    ("9780747532743", "Harry Potter and the Philosopher's Stone", "J. K. Rowling", "Fantasy", 4),
    ("9780451524935", "1984", "George Orwell", "Fiction", 3),
    ("9780307465351", "The Lean Startup", "Eric Ries", "Business", 2),
    ("9780262046305", "Artificial Intelligence: A Modern Approach", "Stuart Russell", "Artificial Intelligence", 2),
]

MEMBERS = [
    ("Aarav Sharma", "aarav.sharma@example.com", "9876543210"),
    ("Ananya Iyer", "ananya.iyer@example.com", "9820134567"),
    ("Rohan Mehta", "rohan.mehta@example.com", "9819234560"),
    ("Ishita Desai", "ishita.desai@example.com", "9892012345"),
    ("Kabir Nair", "kabir.nair@example.com", "9769123450"),
    ("Priya Kulkarni", "priya.kulkarni@example.com", "9820456712"),
    ("Aditya Rao", "aditya.rao@example.com", "9930124567"),
    ("Meera Shah", "meera.shah@example.com", "9819876543"),
    ("Arjun Patel", "arjun.patel@example.com", "9867012345"),
    ("Sara Khan", "sara.khan@example.com", "9920345678"),
    ("Dev Malhotra", "dev.malhotra@example.com", "9892123456"),
    ("Nisha Menon", "nisha.menon@example.com", "9810012345"),
    ("Vikram Joshi", "vikram.joshi@example.com", "9768001234"),
    ("Tara Fernandes", "tara.fernandes@example.com", "9822001234"),
    ("Neel Shah", "neel.shah@example.com", "9870001234"),
]

def main():
    if not DB_PATH.exists():
        raise SystemExit(
            f"Database not found at {DB_PATH}. Run the application once first "
            "so database.py can initialize it."
        )

    today = date.today()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        cur = conn.cursor()

        # Migrate the original sample member to a normal-looking email.
        cur.execute(
            "UPDATE members SET email = ? WHERE email = ?",
            ("aarav.sharma@example.com", "aarav.library.demo@example.com"),
        )

        cur.executemany(
            """INSERT OR IGNORE INTO books
               (isbn, title, author, category, total_copies, available_copies)
               VALUES (?, ?, ?, ?, ?, ?)""",
            [(isbn, title, author, category, copies, copies)
             for isbn, title, author, category, copies in BOOKS],
        )

        # Keep the existing member record and its transaction history.
        for name, email, phone in MEMBERS:
            cur.execute(
                """INSERT OR IGNORE INTO members (name, email, phone, join_date)
                   VALUES (?, ?, ?, ?)""",
                (name, email, phone, (today - timedelta(days=30 + len(name) * 7)).isoformat()),
            )

        book_ids = {
            isbn: book_id
            for book_id, isbn in cur.execute("SELECT book_id, isbn FROM books").fetchall()
        }
        member_ids = {
            email: member_id
            for member_id, email in cur.execute("SELECT member_id, email FROM members").fetchall()
        }

        # Each tuple: ISBN, member email, days ago issued, loan duration, returned?
        loans = [
            ("9780201633610", "ananya.iyer@example.com", 42, 14, True),
            ("9780134494166", "rohan.mehta@example.com", 35, 14, True),
            ("9781492052203", "ishita.desai@example.com", 25, 14, True),
            ("9780062315007", "kabir.nair@example.com", 20, 14, True),
            ("9780143127741", "priya.kulkarni@example.com", 18, 14, True),
            ("9781501124020", "aditya.rao@example.com", 16, 14, True),
            ("9780134853987", "meera.shah@example.com", 12, 14, True),
            ("9780066620992", "arjun.patel@example.com", 10, 14, True),
            ("9781098104030", "sara.khan@example.com", 8, 14, True),
            ("9780743273565", "dev.malhotra@example.com", 6, 14, True),
            ("9781491957660", "nisha.menon@example.com", 3, 14, False),
            ("9780262035613", "vikram.joshi@example.com", 20, 14, False),
            ("9780135166307", "tara.fernandes@example.com", 5, 14, False),
            ("9781617294433", "neel.shah@example.com", 2, 14, False),
            ("9780132350884", "aarav.sharma@example.com", 1, 14, False),
            ("9780451524935", "ananya.iyer@example.com", 30, 14, False),
            ("9780307465351", "rohan.mehta@example.com", 4, 14, False),
            ("9780262046305", "ishita.desai@example.com", 9, 14, False),
            ("9780321125217", "kabir.nair@example.com", 15, 14, False),
        ]

        inserted = 0
        for isbn, email, days_ago, loan_days, returned in loans:
            book_id = book_ids[isbn]
            member_id = member_ids[email]
            issue_date = today - timedelta(days=days_ago)
            due_date = issue_date + timedelta(days=loan_days)
            return_date = due_date - timedelta(days=2) if returned else None
            status = "Returned" if returned else "Issued"

            exists = cur.execute(
                """SELECT 1 FROM transactions
                   WHERE book_id = ? AND member_id = ? AND issue_date = ?""",
                (book_id, member_id, issue_date.isoformat()),
            ).fetchone()

            if not exists:
                cur.execute(
                    """INSERT INTO transactions
                       (book_id, member_id, issue_date, due_date, return_date, status)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (book_id, member_id, issue_date.isoformat(),
                     due_date.isoformat(), return_date.isoformat() if return_date else None,
                     status),
                )
                inserted += 1

        # Derive availability from active loans, preserving inventory consistency.
        cur.execute(
            """UPDATE books
               SET available_copies = MAX(
                   0,
                   total_copies - (
                       SELECT COUNT(*) FROM transactions
                       WHERE transactions.book_id = books.book_id
                         AND transactions.status = 'Issued'
                   )
               )"""
        )

        conn.commit()
        print("Library records loaded successfully.")
        print(f"Books in database: {cur.execute('SELECT COUNT(*) FROM books').fetchone()[0]}")
        print(f"Members in database: {cur.execute('SELECT COUNT(*) FROM members').fetchone()[0]}")
        print(f"Transactions in database: {cur.execute('SELECT COUNT(*) FROM transactions').fetchone()[0]}")
        print(f"New transactions added in this run: {inserted}")
        print("Existing records were retained; rerunning this script will not duplicate its seed records.")

    except sqlite3.Error:
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    main()
