# Library Management System

An intermediate-level library management application built using Python, SQLite and Streamlit. Manages book inventory, member records, lending transactions, returns and overdue books through an interactive dashboard.

## Live Application

https://digital-lms.streamlit.app/

## Features

Book Management
- Add new book records.
- Search books by relevant details.
- Update book information.
- Remove book records when permitted.
- Track total and available book copies.

Member Management
- Register library members.
- Manage member information.
- Search and update member records.
- Validate member inputs.

Book Lending and Returns
- Issue books to registered members.
- Track issue dates and due dates.
- Process book returns.
- Maintain lending transaction records.
- Update book availability during lending and return operations.

Transaction History
- View lending and return records.
- Review transaction details.
- Track book and member information associated with transactions.

Overdue Monitoring
- Identify overdue books.
- Monitor lending records against due dates.

Dashboard and Reporting
- View total book copies.
- Monitor available and borrowed copies.
- Track registered members.
- View active loans and overdue loans.
- Visualize inventory by category.
- Export inventory records to CSV.

## Technology Stack

- Python
- SQLite
- Streamlit
- Pandas

## Project Overview

The application provides a centralized interface for managing library books, members and lending operations. It uses object-oriented programming, SQLite database connectivity, CRUD operations, validation and data visualization.

## System Architecture

The application follows a layered structure separating the user interface, business logic, data models and database operations.

flowchart TD
    A[Streamlit User Interface] --> B[Service Layer]
    B --> C[Data Models]
    B --> D[Database Layer]
    D --> E[(SQLite Database)]

    A --> F[Dashboard and Reports]
    B --> G[Validation and Business Logic]

Architecture Components

- Presentation Layer: Streamlit interface for user interactions, forms, tables, dashboard metrics and reporting.

- Service Layer: Handles application operations, business rules, book and member workflows, lending and return operations.

- Model Layer: Represents application entities such as books, members and lending transactions.

- Database Layer: Handles database connectivity and SQL operations.

- SQLite: Stores application records locally using a relational database.

## Project Structure

LibraryManagementSystem/
│
├── app.py
├── database.py
├── models.py
├── services.py
├── test_services.py
├── requirements.txt
├── README.md
├── .gitignore
└── screenshots/
    ├── dashboard.png
    ├── inventory.png
    ├── books.png
    ├── members.png
    ├── issue-return.png
    └── transactions.png

## Run Locally

1. Clone the repository: 
 
  `git clone https://github.com/shreya100504/lms-application.git`
  
2. Navigate to the project directory
 
  `cd lms-application`
  
3. Create and activate a virtual environment.
4. Install dependencies:

   `pip install -r requirements.txt`

5. Run the application:

   `streamlit run app.py`

The application will open in your browser, typically at:

  http://localhost:8501

## Future Enhancements

- User authentication and role-based access control.
- Book reservation and waiting-list management.
- Automated email reminders for due dates.
- Fine calculation for overdue books.
- Advanced search and filtering.
- Migration to a managed database for production deployment.
- Automated test coverage for application workflows.

## Developed With

Python | SQLite | Streamlit
