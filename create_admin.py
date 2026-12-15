import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
INSERT INTO users (username, password, role, borrower_id)
VALUES (?, ?, ?, ?)
""", (
    "Kavi",
    "5334",     # Replace with your password
    "lender",
    None
))

conn.commit()
conn.close()

print("Admin account created successfully!")