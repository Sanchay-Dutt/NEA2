import sqlite3

def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS teachers (
            email TEXT PRIMARY KEY,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()

def add_teacher(email, password):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO teachers (email, password) VALUES (?, ?)", (email, password))
    conn.commit()
    conn.close()

def check_teacher(email, password):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("SELECT password FROM teachers WHERE email=?", (email,))
    row = c.fetchone()
    conn.close()
    return row and row[0] == password

def update_password(email, new_password):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("UPDATE teachers SET password=? WHERE email=?", (new_password, email))
    conn.commit()
    conn.close()

def teacher_exists(email):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("SELECT email FROM teachers WHERE email=?", (email,))
    row = c.fetchone()
    conn.close()
    return row is not None
