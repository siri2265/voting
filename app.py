from flask import Flask, render_template, request, redirect, session
import sqlite3, os

app = Flask(__name__)
app.secret_key = "secret123"

# database path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")

# connect db
def db():
    return sqlite3.connect(DB_PATH)

# create tables automatically
def init_db():
    con = db()

    con.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        voted INTEGER DEFAULT 0
    )
    """)

    con.execute("""
    CREATE TABLE IF NOT EXISTS candidates(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        votes INTEGER DEFAULT 0
    )
    """)

    # insert candidates only first time
    existing = con.execute("SELECT * FROM candidates").fetchall()
    if not existing:
        con.execute("INSERT INTO candidates(name) VALUES ('Alice')")
        con.execute("INSERT INTO candidates(name) VALUES ('Bob')")
        con.execute("INSERT INTO candidates(name) VALUES ('Charlie')")

    con.commit()
    con.close()

init_db()

# ---------------- ROUTES ---------------- #

@app.route("/")
def home():
    return render_template("login.html")

# REGISTER
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        con = db()
        existing = con.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()

        if existing:
            return "User already exists"

        con.execute("INSERT INTO users(username,password,voted) VALUES (?,?,0)", (username,password))
        con.commit()
        return redirect("/")

    return render_template("register.html")

# LOGIN
@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    con = db()
    user = con.execute("SELECT * FROM users WHERE username=? AND password=?", (username,password)).fetchone()

    if user:
        if user[3] == 1:
            return "You already voted!"

        session["user"] = username
        return redirect("/vote")

    return "Invalid Login"

# VOTE
@app.route("/vote", methods=["GET","POST"])
def vote():
    if "user" not in session:
        return redirect("/")

    con = db()

    if request.method == "POST":
        cid = request.form["candidate"]

        con.execute("UPDATE candidates SET votes=votes+1 WHERE id=?", (cid,))
        con.execute("UPDATE users SET voted=1 WHERE username=?", (session["user"],))
        con.commit()

        return redirect("/result")

    candidates = con.execute("SELECT * FROM candidates").fetchall()
    return render_template("vote.html", candidates=candidates)

# RESULT
@app.route("/result")
def result():
    con = db()
    candidates = con.execute("SELECT * FROM candidates").fetchall()
    return render_template("result.html", candidates=candidates)

# LOGOUT
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")

# run
if __name__ == "__main__":
    app.run(debug=True)