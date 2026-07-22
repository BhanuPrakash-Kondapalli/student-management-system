from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

DB = "students.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            course TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

create_table()

@app.route("/")
def home():
    return redirect(url_for("view_students"))

@app.route("/students")
def view_students():
    conn = get_db()

    search = request.args.get("search", "")

    if search:
        students = conn.execute(
            "SELECT * FROM students WHERE name LIKE ? OR course LIKE ?",
            (f"%{search}%", f"%{search}%")
        ).fetchall()
    else:
        students = conn.execute(
            "SELECT * FROM students"
        ).fetchall()

    total = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "view.html",
        students=students,
        total=total,
        search=search
    )

@app.route("/add", methods=["GET", "POST"])
def add_student():

    if request.method == "POST":

        name = request.form["name"]
        age = request.form["age"]
        course = request.form["course"]

        conn = get_db()

        conn.execute(
            "INSERT INTO students(name, age, course) VALUES(?,?,?)",
            (name, age, course)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("view_students"))

    return render_template("add.html")

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    conn = get_db()

    if request.method == "POST":

        name = request.form["name"]
        age = request.form["age"]
        course = request.form["course"]

        conn.execute(
            "UPDATE students SET name=?, age=?, course=? WHERE id=?",
            (name, age, course, id)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("view_students"))

    student = conn.execute(
        "SELECT * FROM students WHERE id=?",
        (id,)
    ).fetchone()

    conn.close()

    return render_template(
        "edit.html",
        student=student
    )

@app.route("/delete/<int:id>")
def delete_student(id):

    conn = get_db()

    conn.execute(
        "DELETE FROM students WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("view_students"))

if __name__ == "__main__":
    app.run(debug=True)