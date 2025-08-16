from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
import config
from bank import BankAccount

app = Flask(__name__)
app.secret_key = "your_secret_key"

# ---------- MySQL Connection ----------
def get_db_connection():
    return mysql.connector.connect(
        host=config.MYSQL_HOST,
        user=config.MYSQL_USER,
        password=config.MYSQL_PASSWORD,
        database=config.MYSQL_DB
    )

# ---------- Routes ----------
@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = get_db_connection()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
            conn.commit()
            return redirect(url_for("login"))
        except:
            return "⚠️ Username already exists!"
        finally:
            cur.close()
            conn.close()
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        user = cur.fetchone()
        cur.close()
        conn.close()
        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        return "❌ Invalid credentials!"
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT balance FROM users WHERE id=%s", (session["user_id"],))
    balance = cur.fetchone()[0]
    cur.close()
    conn.close()
    return render_template("dashboard.html", username=session["username"], balance=balance)

@app.route("/deposit", methods=["POST"])
def deposit():
    amount = float(request.form["amount"])
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE users SET balance = balance + %s WHERE id=%s", (amount, session["user_id"]))
    cur.execute("INSERT INTO transactions (user_id, type, amount) VALUES (%s, %s, %s)", (session["user_id"], "Deposit", amount))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("dashboard"))

@app.route("/withdraw", methods=["POST"])
def withdraw():
    amount = float(request.form["amount"])
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT balance FROM users WHERE id=%s", (session["user_id"],))
    balance = cur.fetchone()[0]
    if amount > balance:
        return "❌ Insufficient funds!"
    cur.execute("UPDATE users SET balance = balance - %s WHERE id=%s", (amount, session["user_id"]))
    cur.execute("INSERT INTO transactions (user_id, type, amount) VALUES (%s, %s, %s)", (session["user_id"], "Withdraw", amount))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("dashboard"))

@app.route("/transactions")
def transactions():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT type, amount, timestamp FROM transactions WHERE user_id=%s", (session["user_id"],))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("transactions.html", transactions=rows)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
