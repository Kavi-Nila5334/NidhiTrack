import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("DELETE FROM payments")
cursor.execute("DELETE FROM loans")
cursor.execute("DELETE FROM borrowers")
cursor.execute("DELETE FROM users")

cursor.execute("DELETE FROM sqlite_sequence WHERE name='payments'")
cursor.execute("DELETE FROM sqlite_sequence WHERE name='loans'")
cursor.execute("DELETE FROM sqlite_sequence WHERE name='borrowers'")
cursor.execute("DELETE FROM sqlite_sequence WHERE name='users'")

conn.commit()

print("Database reset successfully!")

conn.close()