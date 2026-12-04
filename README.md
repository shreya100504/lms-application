# Library Management System

An intermediate-level library management application built using Python, SQLite and Streamlit. Manages book inventory, member records, lending transactions, returns and overdue books through an interactive dashboard.

## Live Application

[**View Live Application**](https://digital-lms.streamlit.app/)

## Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Book Management
![Book Management](screenshots/books.png)

### Member Management
![Member Management](screenshots/members.png)

### Issue and Return
![Issue and Return](screenshots/issue-return.png)

### Transaction History
![Transaction History](screenshots/transactions.png)

### Overdue Books
![Overdue Books](screenshots/overdue-books.png)

## Features

### 1. Book Management
- Add new book records.
- Search books using relevant details.
- Update existing book information.
- Remove book records when permitted.
- Track total and available book copies.

### 2. Member Management
- Register new library members.
- Manage member information.
- Search and update member records.
- Validate member input details.

### 3. Book Lending and Returns
- Issue books to registered members.
- Track issue dates and due dates.
- Process book returns.
- Maintain lending transaction records.
- Automatically update book availability during issue and return operations.

### 4. Transaction History
- View lending and return records.
- Review transaction details.
- Track associated book and member information.

### 5. Overdue Monitoring
- Identify books that have passed their due dates.
- Monitor active lending records.
- Track overdue transactions.

### 6. Dashboard and Reporting
- View total book copies.
- Monitor available and borrowed copies.
- Track registered members.
- View active and overdue loans.
- Visualize book inventory by category.
- Export inventory records to CSV.
  
## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language and application logic |
| Streamlit | Interactive web interface and dashboard |
| SQLite | Relational database for storing application records |
| Pandas | Data handling, tabular display, and CSV export |
| SQL | Database operations and data management |

## Project Overview

The application follows an object-oriented approach and separates the user interface, business logic, data models, and database operations.

It implements CRUD (Create, Read, Update, Delete) operations, input validation, relational database management, and lending workflows.

The system also maintains book availability automatically when books are issued or returned.

## System Architecture

The application follows a layered architecture to separate different responsibilities.

```mermaid
flowchart TD
    A[Streamlit User Interface] --> B[Service Layer]
    B --> C[Data Models]
    B --> D[Database Layer]
    B --> E[Validation and Business Logic]
    D --> F[(SQLite Database)]
    A --> G[Dashboard and Reports]
```

### Architecture Components

- **Presentation Layer:** Streamlit interface for user interactions, forms, tables, dashboard metrics, and reports.
- **Service Layer:** Handles application operations, business rules, book and member management, lending, and return workflows.
- **Model Layer:** Represents application entities such as books, members, and transactions.
- **Database Layer:** Manages database connectivity, table creation, and SQL operations.
- **SQLite Database:** Stores application records in a relational database.

## Project Structure

```text
lms-application/
│
├── app.py
├── database.py
├── models.py
├── services.py
├── seed_data.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── screenshots/
    ├── dashboard.png
    ├── books.png
    ├── members.png
    ├── issue-return.png
    ├── transactions.png
    └── overdue-books.png
```

## Run Locally

### 1. Clone the Repository

```bash
git clone https://github.com/shreya100504/lms-application.git
```

### 2. Navigate to the Project Directory

```bash
cd lms-application
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser, typically at:

[**http://localhost:8501**](http://localhost:8501)

## Future Enhancements

- User authentication and role-based access control.
- Book reservation and waiting-list management.
- Automated email reminders for due dates.
- Fine calculation for overdue books.
- Advanced search and filtering.
- Migration to a managed database for production deployment.
- Automated test coverage for application workflows.

## Developer

**Shreya Gupta**

[GitHub](https://github.com/shreya100504) | [Live Application](https://digital-lms.streamlit.app/)
