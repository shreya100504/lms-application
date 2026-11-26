from contextlib import contextmanager
import sqlite3
from pathlib import Path


class DatabaseManager:
    def __init__(self, db_name="library.db"):
        self.db_path = Path(__file__).parent / db_name
        self.initialize_database()


    @contextmanager
    def get_connection(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")

        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize_database(self):
        try:
            with self.get_connection() as conn:
                conn.executescript("""
                    CREATE TABLE IF NOT EXISTS books (
                        book_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        isbn TEXT UNIQUE NOT NULL,
                        title TEXT NOT NULL,
                        author TEXT NOT NULL,
                        category TEXT NOT NULL,
                        total_copies INTEGER NOT NULL CHECK(total_copies >= 1),
                        available_copies INTEGER NOT NULL
                            CHECK(available_copies >= 0),
                        CHECK(available_copies <= total_copies)
                    );

                    CREATE TABLE IF NOT EXISTS members (
                        member_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        email TEXT UNIQUE NOT NULL,
                        phone TEXT NOT NULL,
                        join_date TEXT NOT NULL
                    );

                    CREATE TABLE IF NOT EXISTS transactions (
                        transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        book_id INTEGER NOT NULL,
                        member_id INTEGER NOT NULL,
                        issue_date TEXT NOT NULL,
                        due_date TEXT NOT NULL,
                        return_date TEXT,
                        status TEXT NOT NULL DEFAULT 'Issued'
                            CHECK(status IN ('Issued', 'Returned')),
                        FOREIGN KEY(book_id) REFERENCES books(book_id)
                            ON DELETE RESTRICT,
                        FOREIGN KEY(member_id) REFERENCES members(member_id)
                            ON DELETE RESTRICT
                    );
                """)
            print("Database initialized successfully.")

        except sqlite3.Error as e:
            print(f"Database initialization error: {e}")
            raise

    def execute_query(self, query, params=()):
        try:
            with self.get_connection() as conn:
                cursor = conn.execute(query, params)
                return cursor.lastrowid

        except sqlite3.Error as e:
            print(f"Database operation error: {e}")
            raise

    def fetch_all(self, query, params=()):
        try:
            with self.get_connection() as conn:
                cursor = conn.execute(query, params)
                return cursor.fetchall()

        except sqlite3.Error as e:
            print(f"Database retrieval error: {e}")
            raise

    def fetch_one(self, query, params=()):
        try:
            with self.get_connection() as conn:
                cursor = conn.execute(query, params)
                return cursor.fetchone()

        except sqlite3.Error as e:
            print(f"Database retrieval error: {e}")
            raise


# What this file does
# - DatabaseManager — OOP class for database management.
# - get_connection() — opens a SQLite connection and enables foreign key enforcement.
# - initialize_database() — creates three tables automatically if they don't already exist.
# - execute_query() — executes insert, update and delete statements.
# - fetch_all() — retrieves multiple records.
# - fetch_one() — retrieves a single record.
# - CHECK constraints — enforce basic database-level rules.
# - UNIQUE constraints — prevent duplicate ISBNs and member emails.
# - FOREIGN KEY constraints — connect books and members to their lending records.