import sqlite3

# ================= DATABASE SETUP =================
def connect_db():
    return sqlite3.connect("student.db")

def create_table():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            course TEXT,
            email TEXT
        )
    """)
    conn.commit()
    conn.close()

# ================= CRUD OPERATIONS =================
def add_student():
    name = input("Enter Name: ")
    age = int(input("Enter Age: "))
    course = input("Enter Course: ")
    email = input("Enter Email: ")

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO students (name, age, course, email) VALUES (?, ?, ?, ?)",
        (name, age, course, email)
    )
    conn.commit()
    conn.close()
    print("✅ Student added successfully!")

def view_students():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()
    conn.close()

    print("\nID | Name | Age | Course | Email")
    print("-" * 50)
    for s in students:
        print(s)

def update_student():
    student_id = int(input("Enter Student ID to update: "))
    name = input("New Name: ")
    age = int(input("New Age: "))
    course = input("New Course: ")
    email = input("New Email: ")

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE students
        SET name=?, age=?, course=?, email=?
        WHERE id=?
    """, (name, age, course, email, student_id))
    conn.commit()
    conn.close()
    print("✅ Student updated successfully!")

def delete_student():
    student_id = int(input("Enter Student ID to delete: "))

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id=?", (student_id,))
    conn.commit()
    conn.close()
    print("✅ Student deleted successfully!")

# ================= MAIN MENU =================
def menu():
    print("\n===== Student Registration Management System =====")
    print("1. Add Student")
    print("2. View Students")
    print("3. Update Student")
    print("4. Delete Student")
    print("5. Exit")

def main():
    create_table()

    while True:
        menu()
        choice = input("Enter your choice: ")

        if choice == "1":
            add_student()
        elif choice == "2":
            view_students()
        elif choice == "3":
            update_student()
        elif choice == "4":
            delete_student()
        elif choice == "5":
            print("👋 Exiting program...")
            break
        else:
            print("❌ Invalid choice! Try again.")

if __name__ == "__main__":
    main()
