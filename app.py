from io import StringIO
import sqlite3
from datetime import date

import pandas as pd
import streamlit as st

from services import LibraryService

# -------------------- CONFIGURATION --------------------

st.set_page_config(
    page_title="Library Management System",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_resource
def get_library_service():
    return LibraryService()


library = get_library_service()

# -------------------- CUSTOM UI STYLING --------------------

st.markdown(
    """
    <style>
    /* Main application */
    .stApp {
        background-color: #0E1117;
    }

    /* Main content width and spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* Headings */
    h1 {
        color: #F1F5F9 !important;
        font-weight: 700 !important;
    }

    h2, h3 {
        color: #E2E8F0 !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #161B22;
        border-right: 1px solid #30363D;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background-color: #1C2330;
        border: 1px solid #303B4B;
        padding: 18px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #A8B3C2;
    }

    [data-testid="stMetricValue"] {
        color: #F8FAFC;
    }

    /* Buttons */
    .stButton > button,
    .stFormSubmitButton > button {
        border-radius: 8px;
        font-weight: 600;
        min-height: 42px;
        transition: all 0.2s ease;
    }

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {
        border-color: #60A5FA;
        color: #60A5FA;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab"] {
        font-weight: 600;
    }

    /* Tables */
    [data-testid="stDataFrame"] {
        border: 1px solid #30363D;
        border-radius: 10px;
        overflow: hidden;
    }

    /* Input fields */
    input, textarea {
        border-radius: 8px !important;
    }

    /* Alert boxes */
    [data-testid="stAlert"] {
        border-radius: 10px;
    }

    /* Dividers */
    hr {
        border-color: #30363D;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# -------------------- UI HELPERS --------------------

def show_error(error):
    if isinstance(error, sqlite3.IntegrityError):
        st.error("Database constraint error: duplicate or invalid record.")
    elif isinstance(error, sqlite3.Error):
        st.error(f"Database error: {error}")
    elif isinstance(error, ValueError):
        st.warning(str(error))
    else:
        st.error(f"An unexpected error occurred: {error}")


def show_table(records):
    if records:
        st.dataframe(
            pd.DataFrame(records),
            width="stretch",
            hide_index=True
        )
    else:
        st.info("No records found.")


def run_action(action, success_message):
    try:
        action()
        st.success(success_message)
        st.rerun()
    except Exception as e:
        show_error(e)


# -------------------- SIDEBAR --------------------

st.sidebar.title("📚 Library Manager")
st.sidebar.caption("Library Management System")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Books",
        "Members",
        "Issue / Return",
        "Transactions",
        "Overdue Books"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Python • SQLite • Streamlit")

# -------------------- DASHBOARD --------------------

if page == "Dashboard":

    st.title("📚 Library Management System")
    st.subheader("Dashboard")
    st.caption("Overview of library inventory and lending activity.")

    try:
        stats = library.get_dashboard_stats()

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Book Copies", stats["total_books"])
        col2.metric("Available Copies", stats["available_books"])
        col3.metric("Borrowed Copies", stats["borrowed_books"])

        col4, col5, col6 = st.columns(3)

        col4.metric("Registered Members", stats["total_members"])
        col5.metric("Active Loans", stats["active_loans"])
        col6.metric("Overdue Loans", stats["overdue_loans"])

        st.divider()


        st.subheader("Inventory Overview")

        books = library.get_all_books()

        if books:

            book_data = pd.DataFrame(
                [
                    {
                        "Book ID": book.book_id,
                        "ISBN": book.isbn,
                        "Title": book.title,
                        "Author": book.author,
                        "Category": book.category,
                        "Total Copies": book.total_copies,
                        "Available": book.available_copies,
                        "Borrowed": (
                            book.total_copies - book.available_copies
                        )
                    }
                    for book in books
                ]
            )

            st.dataframe(
                book_data,
                width="stretch",
                hide_index=True
            )

            csv_buffer = StringIO()
            book_data.to_csv(csv_buffer, index=False)

            st.download_button(
                label="📥 Download Inventory Report (CSV)",
                data=csv_buffer.getvalue(),
                file_name="library_inventory_report.csv",
                mime="text/csv",
                width="stretch"
            )

            st.subheader("Books by Category")

            category_counts = (
                book_data.groupby("Category")["Total Copies"]
                .sum()
                .sort_values(ascending=False)
            )

            st.bar_chart(category_counts)

            st.subheader("Inventory Availability")

            availability_data = book_data[
                ["Title", "Available", "Borrowed"]
            ].set_index("Title")

            st.bar_chart(availability_data)

        else:
            st.info("Add books to see inventory analytics.")


        st.divider()

        st.subheader("Currently Issued Books")

        active_transactions = library.get_active_transactions()

        show_table(active_transactions)

    except Exception as e:
        show_error(e)

# -------------------- BOOK MANAGEMENT --------------------

elif page == "Books":

    st.title("📖 Book Management")
    st.caption("Manage the library's book inventory.")

    tab1, tab2, tab3 = st.tabs(
        ["Add Book", "Search / View", "Update / Delete"]
    )

    # ADD BOOK
    with tab1:

        st.subheader("Add a New Book")

        with st.form("add_book_form"):

            isbn = st.text_input("ISBN", placeholder="Enter ISBN")

            title = st.text_input("Book Title")
            author = st.text_input("Author")
            category = st.text_input("Category")

            total_copies = st.number_input(
                "Total Copies",
                min_value=1,
                max_value=10000,
                value=1,
                step=1
            )

            submitted = st.form_submit_button(
                "Add Book",
                width="stretch"
            )

            if submitted:

                run_action(
                    lambda: library.add_book(
                        isbn, title, author, category, total_copies
                    ),
                    "Book added successfully!"
                )

    # SEARCH / VIEW
    with tab2:

        st.subheader("Search Books")

        keyword = st.text_input(
            "Search by title, author, ISBN or category",
            key="book_search"
        )

        if keyword.strip():

            try:
                books = library.search_books(keyword)

                show_table(
                    [
                        {
                            "Book ID": b.book_id,
                            "ISBN": b.isbn,
                            "Title": b.title,
                            "Author": b.author,
                            "Category": b.category,
                            "Total Copies": b.total_copies,
                            "Available": b.available_copies,
                            "Status": (
                                "Available"
                                if b.is_available
                                else "Out of Stock"
                            )
                        }
                        for b in books
                    ]
                )

            except Exception as e:
                show_error(e)

        else:

            try:
                books = library.get_all_books()

                show_table(
                    [
                        {
                            "Book ID": b.book_id,
                            "ISBN": b.isbn,
                            "Title": b.title,
                            "Author": b.author,
                            "Category": b.category,
                            "Total Copies": b.total_copies,
                            "Available": b.available_copies,
                            "Status": (
                                "Available"
                                if b.is_available
                                else "Out of Stock"
                            )
                        }
                        for b in books
                    ]
                )

            except Exception as e:
                show_error(e)

    # UPDATE / DELETE
    with tab3:

        st.subheader("Update or Delete a Book")

        books = library.get_all_books()

        if books:

            book_options = {
                f"{b.book_id} | {b.title} | {b.isbn}": b.book_id
                for b in books
            }

            selected_label = st.selectbox(
                "Select Book",
                list(book_options.keys())
            )

            selected_book_id = book_options[selected_label]
            selected_book = library.get_book(selected_book_id)

            st.write(
                f"Currently borrowed: "
                f"{selected_book.total_copies - selected_book.available_copies}"
            )

            with st.form("update_book_form"):

                new_isbn = st.text_input(
                    "ISBN",
                    value=selected_book.isbn
                )

                new_title = st.text_input(
                    "Title",
                    value=selected_book.title
                )

                new_author = st.text_input(
                    "Author",
                    value=selected_book.author
                )

                new_category = st.text_input(
                    "Category",
                    value=selected_book.category
                )

                new_total = st.number_input(
                    "Total Copies",
                    min_value=1,
                    max_value=10000,
                    value=selected_book.total_copies,
                    step=1
                )

                update_button = st.form_submit_button(
                    "Update Book",
                    width="stretch"
                )

                if update_button:

                    run_action(
                        lambda: library.update_book(
                            selected_book_id,
                            new_isbn,
                            new_title,
                            new_author,
                            new_category,
                            new_total
                        ),
                        "Book updated successfully!"
                    )

            st.divider()

            st.warning(
                "Books with transaction history cannot be deleted."
            )

            if st.button(
                "Delete Selected Book",
                type="secondary",
                width="stretch"
            ):

                run_action(
                    lambda: library.delete_book(selected_book_id),
                    "Book deleted successfully!"
                )

        else:
            st.info("No books available to update or delete.")

# -------------------- MEMBER MANAGEMENT --------------------

elif page == "Members":

    st.title("👥 Member Management")
    st.caption("Register and manage library members.")

    tab1, tab2, tab3 = st.tabs(
        ["Register Member", "Search / View", "Update / Delete"]
    )

    # REGISTER MEMBER
    with tab1:

        st.subheader("Register a New Member")

        with st.form("add_member_form"):

            name = st.text_input("Full Name")
            email = st.text_input("Email Address")
            phone = st.text_input(
                "Phone Number",
                placeholder="10-digit phone number"
            )

            submitted = st.form_submit_button(
                "Register Member",
                width="stretch"
            )

            if submitted:

                run_action(
                    lambda: library.add_member(name, email, phone),
                    "Member registered successfully!"
                )

    # SEARCH / VIEW
    with tab2:

        st.subheader("Search Members")

        keyword = st.text_input(
            "Search by name, email or phone",
            key="member_search"
        )

        try:

            members = (
                library.search_members(keyword)
                if keyword.strip()
                else library.get_all_members()
            )

            show_table(
                [
                    {
                        "Member ID": m.member_id,
                        "Name": m.name,
                        "Email": m.email,
                        "Phone": m.phone,
                        "Join Date": m.join_date
                    }
                    for m in members
                ]
            )

        except Exception as e:
            show_error(e)

    # UPDATE / DELETE
    with tab3:

        st.subheader("Update or Delete a Member")

        members = library.get_all_members()

        if members:

            member_options = {
                f"{m.member_id} | {m.name} | {m.email}": m.member_id
                for m in members
            }

            selected_label = st.selectbox(
                "Select Member",
                list(member_options.keys())
            )

            selected_member_id = member_options[selected_label]
            selected_member = library.get_member(selected_member_id)

            with st.form("update_member_form"):

                new_name = st.text_input(
                    "Name",
                    value=selected_member.name
                )

                new_email = st.text_input(
                    "Email",
                    value=selected_member.email
                )

                new_phone = st.text_input(
                    "Phone",
                    value=selected_member.phone
                )

                update_button = st.form_submit_button(
                    "Update Member",
                    width="stretch"
                )

                if update_button:

                    run_action(
                        lambda: library.update_member(
                            selected_member_id,
                            new_name,
                            new_email,
                            new_phone
                        ),
                        "Member updated successfully!"
                    )

            st.divider()

            st.warning(
                "Members with transaction history cannot be deleted."
            )

            if st.button(
                "Delete Selected Member",
                type="secondary",
                width="stretch"
            ):

                run_action(
                    lambda: library.delete_member(selected_member_id),
                    "Member deleted successfully!"
                )

        else:
            st.info("No members available to update or delete.")

# -------------------- ISSUE / RETURN --------------------

elif page == "Issue / Return":

    st.title("🔄 Issue & Return Books")
    st.caption("Manage lending and book returns.")

    tab1, tab2 = st.tabs(["Issue a Book", "Return a Book"])

    # ISSUE
    with tab1:

        st.subheader("Issue a Book")

        books = library.get_all_books()
        members = library.get_all_members()

        available_books = [
            b for b in books if b.available_copies > 0
        ]

        if available_books and members:

            book_options = {
                f"{b.book_id} | {b.title} "
                f"({b.available_copies} available)": b.book_id
                for b in available_books
            }

            member_options = {
                f"{m.member_id} | {m.name} | {m.email}": m.member_id
                for m in members
            }

            with st.form("issue_book_form"):

                selected_book_label = st.selectbox(
                    "Select Book",
                    list(book_options.keys())
                )

                selected_member_label = st.selectbox(
                    "Select Member",
                    list(member_options.keys())
                )

                loan_days = st.number_input(
                    "Loan Period (Days)",
                    min_value=1,
                    max_value=90,
                    value=14
                )

                submitted = st.form_submit_button(
                    "Issue Book",
                    width="stretch"
                )

                if submitted:

                    book_id = book_options[selected_book_label]
                    member_id = member_options[selected_member_label]

                    run_action(
                        lambda: library.issue_book(
                            book_id, member_id, loan_days
                        ),
                        "Book issued successfully!"
                    )

        else:

            if not books:
                st.info("Add books before issuing.")

            elif not available_books:
                st.warning("No books are currently available.")

            if not members:
                st.info("Register members before issuing books.")

    # RETURN
    with tab2:

        st.subheader("Process a Book Return")

        active_transactions = library.get_active_transactions()

        if active_transactions:

            transaction_options = {
                (
                    f"Transaction {t['transaction_id']} | "
                    f"{t['book_title']} | {t['member_name']} | "
                    f"Due: {t['due_date']}"
                ): t["transaction_id"]
                for t in active_transactions
            }

            selected_transaction_label = st.selectbox(
                "Select Active Transaction",
                list(transaction_options.keys())
            )

            selected_transaction_id = transaction_options[
                selected_transaction_label
            ]

            if st.button(
                "Process Return",
                type="primary",
                width="stretch"
            ):

                run_action(
                    lambda: library.return_book(
                        selected_transaction_id
                    ),
                    "Book returned successfully!"
                )

        else:
            st.info("No active lending transactions.")

# -------------------- TRANSACTIONS --------------------

elif page == "Transactions":

    st.title("📋 Transaction History")
    st.caption("Review all book lending and return records.")

    try:

        transactions = library.get_all_transactions()

        if transactions:

            df = pd.DataFrame(transactions)

            df["due_date"] = pd.to_datetime(
                df["due_date"], errors="coerce"
            )

            today = pd.Timestamp(date.today())

            df["Loan Status"] = df.apply(
                lambda row: (
                    "Overdue"
                    if row["status"] == "Issued"
                    and pd.notna(row["due_date"])
                    and row["due_date"] < today
                    else row["status"]
                ),
                axis=1
            )

            st.dataframe(
                df,
                width="stretch",
                hide_index=True
            )

        else:
            st.info("No transaction history available.")

    except Exception as e:
        show_error(e)

# -------------------- OVERDUE BOOKS --------------------

elif page == "Overdue Books":

    st.title("⏰ Overdue Books")
    st.caption("Books that have passed their due date and remain unreturned.")

    try:

        overdue = library.get_overdue_transactions()

        if overdue:

            st.warning(
                f"{len(overdue)} overdue lending record(s) found."
            )

            show_table(overdue)

        else:

            st.success("No overdue books currently.")

    except Exception as e:
        show_error(e)


# -------------------- FOOTER --------------------

st.sidebar.divider()

st.sidebar.markdown(
    """
    <div style="text-align:center; padding:10px 0;">
        <p style="font-weight:600; color:#E2E8F0;">
            📚 Library Management System
        </p>
        <p style="font-size:12px; color:#94A3B8;">
            Python • SQLite • Streamlit
        </p>
        <p style="font-size:12px; color:#64748B;">
            Inventory & Lending Management
        </p>
    </div>
    """,
    unsafe_allow_html=True
)