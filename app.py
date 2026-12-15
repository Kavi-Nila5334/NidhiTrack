from flask import Flask, render_template, request, redirect, session
import sqlite3
app = Flask(__name__)
app.secret_key = "NidhiTrack@2026"

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute("""
        SELECT role, borrower_id
        FROM users
        WHERE username = ?
        AND password = ?
        """, (username, password))

        user = cursor.fetchone()

        conn.close()

        if user:

            role = user[0]

            if role == "lender":

                session["role"] = "lender"
                session["username"] = username

                return redirect("/dashboard")

            elif role == "borrower":

                borrower_id = user[1]

                session["role"] = "borrower"
                session["username"] = username
                session["borrower_id"] = borrower_id

                return redirect("/borrower_dashboard")

        return "Invalid Login"

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():

    if session.get("role") != "lender":
        return redirect("/")
    
    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM borrowers")
    total_borrowers = cursor.fetchone()[0]

    cursor.execute("""
    SELECT COUNT(*)
    FROM loans
    WHERE status = 'Active'
    """)
    active_loans = cursor.fetchone()[0]

    cursor.execute("""
    SELECT COUNT(*)
    FROM loans
    WHERE status = 'Closed'
    """)
    closed_loans = cursor.fetchone()[0]

    cursor.execute("""
    SELECT SUM(remaining_balance)
    FROM loans
    """)
    outstanding = cursor.fetchone()[0]

    if outstanding is None:
        outstanding = 0

    cursor.execute("""
    SELECT SUM(amount_paid)
    FROM payments
    """)
    collections = cursor.fetchone()[0]

    if collections is None:
        collections = 0

    conn.close()

    return render_template(
        "dashboard.html",
        total_borrowers=total_borrowers,
        active_loans=active_loans,
        closed_loans=closed_loans,
        outstanding=outstanding,
        collections=collections
    )

@app.route("/add_borrower", methods=["GET", "POST"])
def add_borrower():

    if session.get("role") != "lender":
        return redirect("/")
    
    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        address = request.form["address"]
        aadhaar = request.form["aadhaar"]
        occupation = request.form["occupation"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO borrowers
        (name, phone, address, aadhaar, occupation)
        VALUES (?, ?, ?, ?, ?)
        """, (name, phone, address, aadhaar, occupation))

        conn.commit()
        conn.close()

        print("Borrower Saved To Database")

    return render_template("add_borrower.html")

# ADD THIS NEW ROUTE HERE

@app.route("/borrowers")
def borrowers():

    if session.get("role") != "lender":
        return redirect("/")
    
    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM borrowers")

    borrowers = cursor.fetchall()

    conn.close()

    return render_template(
        "borrowers.html",
        borrowers=borrowers
    )

@app.route("/borrower/<int:borrower_id>")
def borrower_details(borrower_id):

    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM borrowers
    WHERE id = ?
    """, (borrower_id,))

    borrower = cursor.fetchone()

    cursor.execute("""
    SELECT *
    FROM loans
    WHERE borrower_id = ?
    """, (borrower_id,))

    loans = cursor.fetchall()
    total_loans = len(loans)
    total_borrowed = 0
    outstanding_balance = 0
    active_loans = 0
    closed_loans = 0

    for loan in loans:

        total_borrowed += loan[2]

        outstanding_balance += loan[7]

        if loan[8] == "Active":
            active_loans += 1
        else:
            closed_loans += 1

    conn.close()

    return render_template(
        "borrower_details.html",
        total_loans=total_loans,
        borrower=borrower,
        loans=loans,
        total_borrowed=total_borrowed,
        outstanding_balance=outstanding_balance,
        active_loans=active_loans,
        closed_loans=closed_loans
    )

@app.route("/add_loan", methods=["GET", "POST"])
def add_loan():

    if session.get("role") != "lender":
        return redirect("/")
    
    if request.method == "POST":

        borrower_id = request.form["borrower_id"]
        loan_amount = float(request.form["loan_amount"])
        interest_type = request.form["interest_type"]
        interest_rate = float(request.form["interest_rate"])
        duration = int(request.form["duration"])
        start_date = request.form["start_date"]
        if interest_type == "Flat Monthly":

            total_interest = (
                loan_amount *
                (interest_rate / 100) *
                duration
            )

            remaining_balance = (
                loan_amount +
                total_interest
            )

        elif interest_type == "Simple Interest":

            total_interest = (
                loan_amount *
                interest_rate *
                duration
            ) / 100

            remaining_balance = (
                loan_amount +
                total_interest
            )

        else:

            total_interest = 0

            remaining_balance = loan_amount
        
        print("Loan Saved")
        print("Borrower ID:",borrower_id)
        print("Loan amount:",loan_amount)
        print("Total Interest:", total_interest)
        print("Remaining Balance:", remaining_balance)
        conn = sqlite3.connect("database.db")

        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO loans
        (
            borrower_id,
            loan_amount,
            interest_type,
            interest_rate,
            duration,
            start_date,
            remaining_balance,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            borrower_id,
            loan_amount,
            interest_type,
            interest_rate,
            duration,
            start_date,
            remaining_balance,
            "Active"
        ))

        conn.commit()

        conn.close()

        print("Loan Saved To Database")
    return render_template("add_loan.html")

@app.route("/add_payment", methods=["GET", "POST"])
def add_payment():

    if session.get("role") != "lender":
        return redirect("/")
    
    if request.method == "POST":

        loan_id = request.form["loan_id"]
        payment_date = request.form["payment_date"]
        amount_paid = float(request.form["amount_paid"])
        remarks = request.form["remarks"]
        conn = sqlite3.connect("database.db")

        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO payments
        (
            loan_id,
            payment_date,
            amount_paid,
            remarks
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            loan_id,
            payment_date,
            amount_paid,
            remarks
        ))
        cursor.execute("""
        SELECT remaining_balance
        FROM loans
        WHERE id = ?
        """, (loan_id,))

        loan = cursor.fetchone()

        if loan is None:
            return "Loan ID not found"

        current_balance = loan[0]

        new_balance = current_balance - amount_paid

        cursor.execute("""
        UPDATE loans
        SET remaining_balance = ?
        WHERE id = ?
        """,
        (
            new_balance,
            loan_id
        ))

        if new_balance <= 0:

            cursor.execute("""
            UPDATE loans
            SET status = 'Closed'
            WHERE id = ?
            """,
            (loan_id,))

        conn.commit()

        conn.close()

        print("Payment Saved")
        print("Old Balance:", current_balance)
        print("New Balance:", new_balance)
        print("Payment Recorded")
        print("Loan ID:", loan_id)
        print("Amount Paid:", amount_paid)

        return redirect("/payment_history")

    return render_template("add_payment.html")

@app.route("/loans")
def loans():

    if session.get("role") != "lender":
        return redirect("/")
    
    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        loans.id,
        borrowers.name,
        loans.loan_amount,
        loans.interest_type,
        loans.remaining_balance,
        loans.status

    FROM loans

    JOIN borrowers
    ON loans.borrower_id = borrowers.id
    """)

    loans = cursor.fetchall()

    conn.close()

    return render_template(
        "loans.html",
        loans=loans
    )

@app.route("/reports")
def reports():
    return "Reports Page"

@app.route("/payment_history")
def payment_history():

    if session.get("role") != "lender":
        return redirect("/")
    
    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM payments
    ORDER BY payment_date DESC
    """)

    payments = cursor.fetchall()

    conn.close()

    return render_template(
        "payment_history.html",
        payments=payments
    )

@app.route("/create_login", methods=["GET", "POST"])
def create_login():

    if session.get("role") != "lender":
        return redirect("/")
    
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Load all borrowers for the dropdown
    cursor.execute("SELECT id, name FROM borrowers")
    borrowers = cursor.fetchall()

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]
        role = request.form.get("role")
        print(request.form)
        print("Role =", role)

        if role == "lender":

            cursor.execute("""
            INSERT INTO users
            (username, password, role, borrower_id)
            VALUES (?, ?, ?, ?)
            """,
            (username, password, "lender", None))

        else:

            borrower_id = request.form["borrower_id"]

            cursor.execute("""
            SELECT id
            FROM users
            WHERE borrower_id = ?
            """, (borrower_id,))

            existing = cursor.fetchone()

            if existing:
                conn.close()
                return "This borrower already has a login account."

            cursor.execute("""
            INSERT INTO users
            (username, password, role, borrower_id)
            VALUES (?, ?, ?, ?)
            """,
            (username, password, "borrower", borrower_id))

        conn.commit()
        conn.close()

        return redirect("/")

    conn.close()

    return render_template(
        "create_login.html",
        borrowers=borrowers
    )

@app.route("/borrower_dashboard")
def borrower_dashboard():

    if session.get("role") != "borrower":
        return redirect("/")

    borrower_id = session["borrower_id"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM borrowers
    WHERE id = ?
    """, (borrower_id,))

    borrower = cursor.fetchone()

    cursor.execute("""
    SELECT *
    FROM loans
    WHERE borrower_id = ?
    """, (borrower_id,))

    loans = cursor.fetchall()

    conn.close()

    return render_template(
        "borrower_dashboard.html",
        borrower=borrower,
        loans=loans
    )
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)