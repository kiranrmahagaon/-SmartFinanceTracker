# SmartFinance Tracker

A web-based personal finance management application developed using Python Flask and MySQL. It helps users manage their income, track expenses, monitor monthly budgets, and visualize their financial activities through interactive reports.

## Features

- **User Authentication:** Secure registration and login with password hashing.
- **Dashboard:** View total income, expenses, balance, and recent transactions.
- **Income Management:** Add, edit, view, and delete income records.
- **Expense Management:** Add, edit, view, and delete expenses.
- **Search and Filtering:** Search expenses by title, category, and date.
- **Budget Management:** Set monthly category-wise budgets and monitor spending.
- **Budget Progress:** Visual progress bars to track budget usage.
- **Financial Reports:** Interactive charts showing monthly income, expenses, and category-wise spending.
- **PDF Reports:** Download financial summaries as PDF files.

## Technologies Used

**Frontend**
- HTML5
- CSS3
- JavaScript
- Chart.js

**Backend**
- Python
- Flask

**Database**
- MySQL

**Libraries**
- Flask-Bcrypt
- MySQL Connector
- Python-dotenv
- ReportLab
- Pandas
- Matplotlib

## Project Structure

SmartFinanceTracker/
│
├── app.py
├── database.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── screenshots/
│   ├── login.png
│   ├── register.png
│   ├── dashboard.png
│   ├── income.png
│   ├── expenses.png
│   ├── budget.png
│   └── reports.png
│
├── templates/
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── income.html
│   ├── expenses.html
│   ├── reports.html
│   ├── budget.html
│   ├── edit_income.html
│   └── edit_expense.html
│
└── static/
    ├── css/
    │   └── style.css
    ├── js/
    │   └── script.js
    └── images/


## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Folder


cd SmartFinanceTracker


### 3. Create a Virtual Environment


python -m venv venv


### 4. Activate the Virtual Environment

Windows:


venv\Scripts\activate


### 5. Install Dependencies


pip install -r requirements.txt


### 6. Configure Environment Variables

Create a `.env` file in the project root directory.

Add your own database configuration:

env
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=smart_finance_db
SECRET_KEY=your_secret_key


### 7. Set Up the Database

Create a MySQL database named:


CREATE DATABASE smart_finance_db;

Create the required tables: `users`, `income`, `expenses`, and `budgets`, using the database schema provided with the project.

### 8. Run the Application


python app.py


Open your browser and visit:

http://127.0.0.1:5000/

## Security

- Passwords are stored using password hashing.
- Database credentials are maintained in environment variables.
- User sessions are used for authentication.
- The `.env` file is excluded from Git tracking.

## Future Improvements

- Monthly and yearly financial summaries.
- Additional financial analytics.
- Improved responsive user interface.
- Enhanced data visualization.

## Author

Developed as a personal finance management project using Python Flask and MySQL.

## Application Screenshots

### Login Page
![Login Page](screenshots/login.png)

### Registration Page
![Registration Page](screenshots/register.png)

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Income Management
![Income Management](screenshots/income.png)

### Expense Management
![Expense Management](screenshots/expenses.png)

### Budget Management
![Budget Management](screenshots/budget.png)

### Financial Reports
![Financial Reports](screenshots/reports.png)