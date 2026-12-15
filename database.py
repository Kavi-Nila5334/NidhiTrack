import sqlite3

conn = sqlite3.connect("database.db")

cursor = conn.cursor()

# Borrowers Table

cursor.execute("""
CREATE TABLE IF NOT EXISTS borrowers(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT,

    phone TEXT,

    address TEXT,

    aadhaar TEXT,

    occupation TEXT

)
""")


# Loans Table


cursor.execute("""
CREATE TABLE IF NOT EXISTS loans(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    borrower_id INTEGER,

    loan_amount REAL,

    interest_type TEXT,

    interest_rate REAL,

    duration INTEGER,

    start_date TEXT,

    remaining_balance REAL,

    status TEXT

)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS payments(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    loan_id INTEGER,

    payment_date TEXT,

    amount_paid REAL,

    remarks TEXT

)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    username TEXT UNIQUE,

    password TEXT,

    role TEXT,

    borrower_id INTEGER

)
""")

cursor.execute("""
INSERT OR IGNORE INTO users
(
    username,
    password,
    role
)
VALUES
(
    'admin',
    '1234',
    'lender'
)
""")

conn.commit()

conn.close()

print("Database Created Successfully")

