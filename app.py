from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "bus_tracking_secret"


# ---------------- DATABASE CONNECTION ----------------
def get_db():
    conn = sqlite3.connect("bus_tracking.db")
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- HOME ----------------
@app.route("/")
def home():
    return "Server is running"


@app.route("/bts")
def bts():
    return render_template("bts.html")


# ---------------- STUDENT LOGIN ----------------
@app.route("/student-login", methods=["GET", "POST"])
def student_login():

    if request.method == "POST":

        regno = request.form["regno"]
        password = request.form["password"]

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE user_id=? AND password=? AND role='student'",
            (regno, password)
        ).fetchone()

        conn.close()

        if user:
            session["student_id"] = user["user_id"]
            return redirect(url_for("student_dashboard"))

        return "Invalid Student ID or Password"

    return render_template("student-login.html")


# ---------------- STUDENT DASHBOARD ----------------
@app.route("/student-dashboard")
def student_dashboard():

    student_id = session.get("student_id")

    if not student_id:
        return redirect(url_for("student_login"))

    conn = get_db()

    student = conn.execute("""
        SELECT name, dept, year, bus_number, stop
        FROM students
        WHERE student_id=?
    """, (student_id,)).fetchone()

    conn.close()

    return render_template(
        "student.html",
        name=student["name"],
        dept=student["dept"],
        year=student["year"],
        bus_number=student["bus_number"],
        stop=student["stop"]
    )


# ---------------- DRIVER LOGIN ----------------
@app.route("/driver-login", methods=["GET", "POST"])
def driver_login():

    if request.method == "POST":

        regno = request.form["regno"]
        password = request.form["password"]

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE user_id=? AND password=? AND role='driver'",
            (regno, password)
        ).fetchone()

        conn.close()

        if user:
            session["driver_id"] = user["user_id"]
            return redirect(url_for("driver_dashboard"))

        return "Invalid Driver ID or Password"

    return render_template("driver-login.html")


# ---------------- DRIVER DASHBOARD ----------------
@app.route("/driver-dashboard")
def driver_dashboard():

    driver_id = session.get("driver_id")

    if not driver_id:
        return redirect(url_for("driver_login"))

    conn = get_db()

    driver = conn.execute("""
        SELECT name, bus_number
        FROM drivers
        WHERE driver_id=?
    """, (driver_id,)).fetchone()

    conn.close()

    return render_template(
        "driver.html",
        name=driver["name"],
        bus_number=driver["bus_number"]
    )


# ---------------- ADMIN LOGIN ----------------
@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        regno = request.form["regno"]
        password = request.form["password"]

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE user_id=? AND password=? AND role='admin'",
            (regno, password)
        ).fetchone()

        conn.close()

        if user:
            session["admin_id"] = user["user_id"]
            return redirect(url_for("admin_dashboard"))

        return "Invalid Admin ID or Password"

    return render_template("admin-login.html")


# ---------------- ADMIN DASHBOARD ----------------
@app.route("/admin-dashboard")
def admin_dashboard():

    admin_id = session.get("admin_id")

    if not admin_id:
        return redirect(url_for("admin_login"))

    return render_template("admin.html")



# ---------------- TRACK BUS ----------------
@app.route('/track_bus')
def track_bus():

    conn = get_db()

    # get bus location from buses table
    bus = conn.execute(
        "SELECT * FROM buses LIMIT 1"
    ).fetchone()

    conn.close()

    return render_template("track_bus.html", bus=bus)

# ---------------- EDIT PROFILE ----------------
@app.route("/edit_profile")
def edit_profile():
    return render_template("edit_profile.html")


@app.route("/update_profile", methods=["POST"])
def update_profile():

    name = request.form["name"]
    dept = request.form["dept"]
    year = request.form["year"]

    conn = get_db()

    conn.execute(
        "UPDATE students SET name=?, dept=?, year=? WHERE student_id=?",
        (name, dept, year, session["student_id"])
    )

    conn.commit()
    conn.close()

    return redirect(url_for("student_dashboard"))


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("bts"))


# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    app.run(debug=True)





