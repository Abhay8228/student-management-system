import sqlite3

def connect_db():
    return sqlite3.connect("student.db")

def create_subject_table():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_code TEXT UNIQUE,
            subject_name TEXT
        )
    """)

    cur.execute("""
        INSERT OR IGNORE INTO subjects (subject_code, subject_name)
        VALUES 
        ('CS101','Programming'),
        ('CS102','DBMS'),
        ('CS103','Operating Systems')
    """)

    conn.commit()
    conn.close()

create_subject_table()
