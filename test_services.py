
from services import LibraryService


library = LibraryService()

try:
    # 1. Add a book
    book_id = library.add_book(
        isbn="9780132350884",
        title="Clean Code",
        author="Robert C. Martin",
        category="Software Engineering",
        total_copies=3
    )

    print(f"Book added: ID {book_id}")

    # 2. Add a member
    member_id = library.add_member(
        name="Aarav Sharma",
        email="aarav.library.demo@example.com",
        phone="9876543210"
    )

    print(f"Member added: ID {member_id}")

    # 3. Issue a book
    transaction_id = library.issue_book(
        book_id=book_id,
        member_id=member_id,
        loan_days=14
    )

    print(f"Book issued. Transaction ID: {transaction_id}")

    # 4. Check inventory
    book = library.get_book(book_id)

    print(f"Available copies: {book.available_copies}")

    # 5. Return a book
    library.return_book(transaction_id)

    print("Book returned successfully.")

    # 6. Check inventory again
    book = library.get_book(book_id)

    print(f"Available copies after return: {book.available_copies}")

    # 7. Dashboard
    stats = library.get_dashboard_stats()

    print("Dashboard:", stats)

except Exception as e:
    print("Test error:", e)

