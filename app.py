from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_bcrypt import Bcrypt
from database import get_connection
import os
from dotenv import load_dotenv
from flask import make_response
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
from datetime import datetime

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY")

bcrypt = Bcrypt(app)


@app.route('/')
def home():
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

        connection = get_connection()

        if connection:
            cursor = connection.cursor()

            try:
                cursor.execute(
                    "INSERT INTO users (full_name, email, password) VALUES (%s, %s, %s)",
                    (name, email, hashed_password)
                )

                connection.commit()

                flash("Registration successful! Please login.", "success")

                return redirect(url_for('login'))

            except Exception:
                flash("Email already exists or registration failed.", "danger")

            finally:
                cursor.close()
                connection.close()

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        connection = get_connection()

        if connection:
            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                "SELECT * FROM users WHERE email = %s",
                (email,)
            )

            user = cursor.fetchone()

            cursor.close()
            connection.close()

            if user and bcrypt.check_password_hash(user['password'], password):

                session['user_id'] = user['user_id']
                session['user_name'] = user['full_name']

                return redirect(url_for('dashboard'))

            else:
                flash("Invalid email or password.", "danger")

        else:
            flash("Database connection failed.", "danger")

    return render_template('login.html')


@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    connection = get_connection()

    if not connection:
        flash("Database connection failed.", "danger")
        return redirect(url_for('login'))

    cursor = connection.cursor(dictionary=True)

    user_id = session['user_id']

    cursor.execute(
        "SELECT COALESCE(SUM(amount), 0) AS total FROM income WHERE user_id = %s",
        (user_id,)
    )
    total_income = cursor.fetchone()['total']

    cursor.execute(
        "SELECT COALESCE(SUM(amount), 0) AS total FROM expenses WHERE user_id = %s",
        (user_id,)
    )
    total_expenses = cursor.fetchone()['total']

    balance = total_income - total_expenses

    cursor.execute(
        "SELECT COALESCE(SUM(budget_amount), 0) AS total FROM budgets WHERE user_id = %s",
        (user_id,)
    )
    total_budget = cursor.fetchone()['total']

    cursor.execute("""
        SELECT title AS description, amount, expense_date AS transaction_date,
        'Expense' AS type
        FROM expenses
        WHERE user_id = %s

        UNION ALL

        SELECT source AS description, amount, income_date AS transaction_date,
        'Income' AS type
        FROM income
        WHERE user_id = %s

        ORDER BY transaction_date DESC
        LIMIT 5
    """, (user_id, user_id))

    transactions = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'dashboard.html',
        name=session['user_name'],
        total_income=total_income,
        total_expenses=total_expenses,
        balance=balance,
        total_budget=total_budget,
        transactions=transactions
    )

@app.route('/income', methods=['GET', 'POST'])
def income():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        source = request.form['source']
        amount = request.form['amount']
        income_date = request.form['income_date']
        notes = request.form['notes']

        cursor.execute("""
            INSERT INTO income (user_id, source, amount, income_date, notes)
            VALUES (%s, %s, %s, %s, %s)
        """, (session['user_id'], source, amount, income_date, notes))

        connection.commit()
        flash("Income added successfully!", "success")

    cursor.execute("""
        SELECT * FROM income
        WHERE user_id = %s
        ORDER BY income_date DESC
    """, (session['user_id'],))

    incomes = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('income.html', incomes=incomes)

@app.route('/expenses', methods=['GET', 'POST'])
def expenses():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    connection = get_connection()

    if not connection:
        flash("Database connection failed.", "danger")
        return redirect(url_for('dashboard'))

    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        title = request.form['title']
        amount = request.form['amount']
        category = request.form['category']
        expense_date = request.form['expense_date']
        notes = request.form['notes']

        cursor.execute("""
            INSERT INTO expenses
            (user_id, title, amount, category, expense_date, notes)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            session['user_id'],
            title,
            amount,
            category,
            expense_date,
            notes
        ))

        connection.commit()
        flash("Expense added successfully!", "success")

    cursor.execute("""
        SELECT * FROM expenses
        WHERE user_id = %s
        ORDER BY expense_date DESC
    """, (session['user_id'],))

    expense_records = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('expenses.html', expenses=expense_records)

@app.route('/reports')
def reports():


    if 'user_id' not in session:
        return redirect(url_for('login'))

    connection = get_connection()

    if not connection:
        flash("Database connection failed.", "danger")
        return redirect(url_for('dashboard'))

    cursor = connection.cursor(dictionary=True)
    user_id = session['user_id']

    cursor.execute("""
        SELECT 
            DATE_FORMAT(income_date, '%Y-%m') AS month,
            SUM(amount) AS total
        FROM income
        WHERE user_id = %s
        GROUP BY DATE_FORMAT(income_date, '%Y-%m')
        ORDER BY month
    """, (user_id,))

    monthly_income = cursor.fetchall()

    cursor.execute("""
        SELECT 
            DATE_FORMAT(expense_date, '%Y-%m') AS month,
            SUM(amount) AS total
        FROM expenses
        WHERE user_id = %s
        GROUP BY DATE_FORMAT(expense_date, '%Y-%m')
        ORDER BY month
    """, (user_id,))

    monthly_expenses = cursor.fetchall()

    cursor.execute("""
        SELECT category, SUM(amount) AS total
        FROM expenses
        WHERE user_id = %s
        GROUP BY category
        ORDER BY total DESC
    """, (user_id,))

    category_expenses = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'reports.html',
        monthly_income=monthly_income,
        monthly_expenses=monthly_expenses,
        category_expenses=category_expenses
    )

@app.route('/download_report')
def download_report():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    connection = get_connection()

    if not connection:
        flash("Database connection failed.", "danger")
        return redirect(url_for('reports'))

    cursor = connection.cursor(dictionary=True)
    user_id = session['user_id']

    cursor.execute("""
        SELECT
            COALESCE((SELECT SUM(amount) FROM income WHERE user_id=%s), 0) AS total_income,
            COALESCE((SELECT SUM(amount) FROM expenses WHERE user_id=%s), 0) AS total_expenses
    """, (user_id, user_id))

    summary = cursor.fetchone()

    cursor.execute("""
        SELECT category, SUM(amount) AS total
        FROM expenses
        WHERE user_id=%s
        GROUP BY category
        ORDER BY total DESC
    """, (user_id,))

    categories = cursor.fetchall()

    cursor.close()
    connection.close()

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    pdf.setTitle("SmartFinance Financial Report")

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, 800, "SmartFinance Tracker")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 775, "Financial Summary Report")
    pdf.drawString(50, 745, "Generated on: " + datetime.now().strftime("%d-%m-%Y"))

    total_income = float(summary['total_income'])
    total_expenses = float(summary['total_expenses'])
    balance = total_income - total_expenses

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 700, "Income and Expense Summary")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 670, f"Total Income: Rs. {total_income:.2f}")
    pdf.drawString(50, 645, f"Total Expenses: Rs. {total_expenses:.2f}")
    pdf.drawString(50, 620, f"Remaining Balance: Rs. {balance:.2f}")

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 570, "Category-wise Expenses")

    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(50, 540, "Category")
    pdf.drawString(300, 540, "Amount")

    y = 515
    pdf.setFont("Helvetica", 11)

    for item in categories:

        if y < 60:
            pdf.showPage()
            y = 800
            pdf.setFont("Helvetica", 11)

        pdf.drawString(50, y, str(item['category']))
        pdf.drawString(300, y, f"Rs. {float(item['total']):.2f}")

        y -= 25

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=SmartFinance_Report.pdf'

    return response

@app.route('/budget', methods=['GET', 'POST'])
def budget():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    connection = get_connection()

    if not connection:
        flash("Database connection failed.", "danger")
        return redirect(url_for('dashboard'))

    cursor = connection.cursor(dictionary=True)
    user_id = session['user_id']

    if request.method == 'POST':
        category = request.form['category']
        budget_amount = request.form['budget_amount']
        budget_month = request.form['budget_month'] + '-01'

        cursor.execute("""
            INSERT INTO budgets
            (user_id, category, budget_amount, budget_month)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
            budget_amount = VALUES(budget_amount)
        """, (user_id, category, budget_amount, budget_month))

        connection.commit()
        flash("Budget saved successfully!", "success")

    cursor.execute("""
        SELECT
            b.budget_id,
            b.category,
            b.budget_amount,
            b.budget_month,
            COALESCE(SUM(e.amount), 0) AS spent
        FROM budgets b
        LEFT JOIN expenses e
            ON b.user_id = e.user_id
            AND b.category = e.category
            AND YEAR(b.budget_month) = YEAR(e.expense_date)
            AND MONTH(b.budget_month) = MONTH(e.expense_date)
        WHERE b.user_id = %s
        GROUP BY b.budget_id, b.category, b.budget_amount, b.budget_month
        ORDER BY b.budget_month DESC
    """, (user_id,))

    budgets = cursor.fetchall()

    for item in budgets:
        item['remaining'] = float(item['budget_amount']) - float(item['spent'])
        item['spent'] = float(item['spent'])
        item['budget_amount'] = float(item['budget_amount'])
        item['exceeded'] = item['spent'] > item['budget_amount']

    cursor.close()
    connection.close()

    return render_template('budget.html', budgets=budgets)

@app.route('/edit_income/<int:income_id>', methods=['GET', 'POST'])
def edit_income(income_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        source = request.form['source']
        amount = request.form['amount']
        income_date = request.form['income_date']
        notes = request.form['notes']

        cursor.execute("""
            UPDATE income
            SET source=%s, amount=%s, income_date=%s, notes=%s
            WHERE income_id=%s AND user_id=%s
        """, (
            source, amount, income_date, notes,
            income_id, session['user_id']
        ))

        connection.commit()
        cursor.close()
        connection.close()

        flash("Income updated successfully!", "success")
        return redirect(url_for('income'))

    cursor.execute("""
        SELECT * FROM income
        WHERE income_id=%s AND user_id=%s
    """, (income_id, session['user_id']))

    income_record = cursor.fetchone()

    cursor.close()
    connection.close()

    if not income_record:
        flash("Income record not found.", "danger")
        return redirect(url_for('income'))

    return render_template('edit_income.html', income=income_record)

@app.route('/delete_income/<int:income_id>', methods=['POST'])
def delete_income(income_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM income
        WHERE income_id=%s AND user_id=%s
    """, (income_id, session['user_id']))

    connection.commit()

    cursor.close()
    connection.close()

    flash("Income deleted successfully!", "success")
    return redirect(url_for('income'))

@app.route('/edit_expense/<int:expense_id>', methods=['GET', 'POST'])
def edit_expense(expense_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    connection = get_connection()

    if not connection:
        flash("Database connection failed.", "danger")
        return redirect(url_for('expenses'))

    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        title = request.form['title']
        amount = request.form['amount']
        category = request.form['category']
        expense_date = request.form['expense_date']
        notes = request.form['notes']

        cursor.execute("""
            UPDATE expenses
            SET title=%s, amount=%s, category=%s,
                expense_date=%s, notes=%s
            WHERE expense_id=%s AND user_id=%s
        """, (
            title, amount, category, expense_date, notes,
            expense_id, session['user_id']
        ))

        connection.commit()
        cursor.close()
        connection.close()

        flash("Expense updated successfully!", "success")
        return redirect(url_for('expenses'))

    cursor.execute("""
        SELECT * FROM expenses
        WHERE expense_id=%s AND user_id=%s
    """, (expense_id, session['user_id']))

    expense_record = cursor.fetchone()

    cursor.close()
    connection.close()

    if not expense_record:
        flash("Expense record not found.", "danger")
        return redirect(url_for('expenses'))

    return render_template('edit_expense.html', expense=expense_record)

@app.route('/delete_expense/<int:expense_id>', methods=['POST'])
def delete_expense(expense_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    connection = get_connection()

    if not connection:
        flash("Database connection failed.", "danger")
        return redirect(url_for('expenses'))

    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM expenses
        WHERE expense_id=%s AND user_id=%s
    """, (expense_id, session['user_id']))

    connection.commit()

    cursor.close()
    connection.close()

    flash("Expense deleted successfully!", "success")
    return redirect(url_for('expenses'))

@app.route('/logout')
def logout():

    session.clear()

    flash("You have logged out successfully.", "success")

    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)