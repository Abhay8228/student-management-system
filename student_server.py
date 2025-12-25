from flask import Flask, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "admin123"

# ================= DATABASE =================
def connect_db():
    return sqlite3.connect("student.db")

def create_tables():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            username TEXT PRIMARY KEY,
            password TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            email TEXT UNIQUE NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT UNIQUE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_code TEXT UNIQUE,
            subject_name TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS student_courses (
            student_id INTEGER,
            course_id INTEGER,
            UNIQUE(student_id, course_id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS student_subjects (
            student_id INTEGER,
            subject_id INTEGER,
            UNIQUE(student_id, subject_id)
        )
    """)

    # Defaults
    cur.execute("INSERT OR IGNORE INTO admin VALUES ('admin','admin123')")
    cur.execute("""
        INSERT OR IGNORE INTO courses (course_name)
        VALUES ('BCA'), ('BTech'), ('MCA')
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

create_tables()

# ================= LOGIN =================
@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        conn = connect_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM admin WHERE username=? AND password=?",
                    (request.form["username"], request.form["password"]))
        admin = cur.fetchone()
        conn.close()
        if admin:
            session["admin"] = admin[0]
            return redirect("/dashboard")

    return """
    <h2>Admin Login</h2>
    <form method="post">
        Username <input name="username"><br><br>
        Password <input type="password" name="password"><br><br>
        <button>Login</button>
    </form>
    """

# ================= DASHBOARD =================
@app.route("/dashboard")
def dashboard():
    if "admin" not in session:
        return redirect("/")

    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM students")
    students = cur.fetchall()
    cur.execute("SELECT * FROM courses")
    courses = cur.fetchall()
    cur.execute("SELECT * FROM subjects")
    subjects = cur.fetchall()
    conn.close()

    def get_courses(sid):
        conn = connect_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT course_name FROM courses c
            JOIN student_courses sc ON c.id=sc.course_id
            WHERE sc.student_id=?
        """,(sid,))
        data = cur.fetchall()
        conn.close()
        return ", ".join(d[0] for d in data) if data else "None"

    def get_subjects(sid):
        conn = connect_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT subject_code FROM subjects s
            JOIN student_subjects ss ON s.id=ss.subject_id
            WHERE ss.student_id=?
        """,(sid,))
        data = cur.fetchall()
        conn.close()
        return ", ".join(d[0] for d in data) if data else "None"

    return f"""
    <style>
        body {{ font-family:Segoe UI; background:#eef2f7; padding:20px; }}
        h2 {{ color:#2c3e50; }}
        .card {{ background:white; padding:15px; border-radius:8px; margin-bottom:20px; }}
        table {{ width:100%; border-collapse:collapse; }}
        th {{ background:#34495e; color:white; }}
        th,td {{ padding:10px; border:1px solid #ccc; text-align:center; }}
        input,select,button {{ padding:6px; }}
        button {{ background:#3498db; color:white; border:none; border-radius:4px; }}
        a {{ color:#e74c3c; text-decoration:none; }}
    </style>

    <h2>Student Registration Management System</h2>
    <a href="/logout">Logout</a>

    <div class="card">
        <h3>Add Student</h3>
        <form method="post" action="/add_student">
            Name <input name="name" required>
            Age <input name="age" required>
            Email <input name="email" required>
            <button>Add</button>
        </form>
    </div>

    <div class="card">
        <h3>Register Course</h3>
        <form method="post" action="/register_course">
            Student <select name="student_id">
                {''.join(f"<option value='{s[0]}'>{s[1]}</option>" for s in students)}
            </select>
            Course <select name="course_id">
                {''.join(f"<option value='{c[0]}'>{c[1]}</option>" for c in courses)}
            </select>
            <button>Register</button>
        </form>
    </div>

    <div class="card">
        <h3>Register Subject</h3>
        <form method="post" action="/register_subject">
            Student <select name="student_id">
                {''.join(f"<option value='{s[0]}'>{s[1]}</option>" for s in students)}
            </select>
            Subject <select name="subject_id">
                {''.join(f"<option value='{sub[0]}'>{sub[1]} - {sub[2]}</option>" for sub in subjects)}
            </select>
            <button>Register</button>
        </form>
    </div>

    <div class="card">
        <h3>Students</h3>
        <table>
            <tr>
                <th>ID</th><th>Name</th><th>Age</th><th>Email</th>
                <th>Courses</th><th>Subjects</th><th>Action</th>
            </tr>
            {''.join(f'''
            <tr>
                <td>{s[0]}</td>
                <td>{s[1]}</td>
                <td>{s[2]}</td>
                <td>{s[3]}</td>
                <td>{get_courses(s[0])}</td>
                <td>{get_subjects(s[0])}</td>
                <td>
                    <a href="/edit/{s[0]}">Edit</a> |
                    <a href="/delete/{s[0]}">Delete</a>
                </td>
            </tr>
            ''' for s in students)}
        </table>
    </div>
    """

# ================= ACTIONS =================
@app.route("/add_student", methods=["POST"])
def add_student():
    try:
        conn = connect_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO students (name,age,email) VALUES (?,?,?)",
                    (request.form["name"],request.form["age"],request.form["email"]))
        conn.commit()
        conn.close()
    except sqlite3.IntegrityError:
        return "<h3>Email already exists</h3><a href='/dashboard'>Back</a>"
    return redirect("/dashboard")

@app.route("/register_course", methods=["POST"])
def register_course():
    try:
        conn = connect_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO student_courses VALUES (?,?)",
                    (request.form["student_id"],request.form["course_id"]))
        conn.commit()
        conn.close()
    except sqlite3.IntegrityError:
        pass
    return redirect("/dashboard")

@app.route("/register_subject", methods=["POST"])
def register_subject():
    try:
        conn = connect_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO student_subjects VALUES (?,?)",
                    (request.form["student_id"],request.form["subject_id"]))
        conn.commit()
        conn.close()
    except sqlite3.IntegrityError:
        pass
    return redirect("/dashboard")

@app.route("/edit/<int:id>", methods=["GET","POST"])
def edit(id):
    conn = connect_db()
    cur = conn.cursor()
    if request.method == "POST":
        cur.execute("UPDATE students SET name=?,age=?,email=? WHERE id=?",
                    (request.form["name"],request.form["age"],request.form["email"],id))
        conn.commit()
        conn.close()
        return redirect("/dashboard")
    cur.execute("SELECT * FROM students WHERE id=?",(id,))
    s = cur.fetchone()
    conn.close()
    return f"""
    <h3>Edit Student</h3>
    <form method="post">
        Name <input name="name" value="{s[1]}"><br><br>
        Age <input name="age" value="{s[2]}"><br><br>
        Email <input name="email" value="{s[3]}"><br><br>
        <button>Update</button>
    </form>
    """

@app.route("/delete/<int:id>")
def delete(id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM student_courses WHERE student_id=?",(id,))
    cur.execute("DELETE FROM student_subjects WHERE student_id=?",(id,))
    cur.execute("DELETE FROM students WHERE id=?",(id,))
    conn.commit()
    conn.close()
    return redirect("/dashboard")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
