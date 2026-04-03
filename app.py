
from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "clave_segura"

def db():
    return sqlite3.connect("database.db")

def init_db():
    con = db()
    cur = con.cursor()

    cur.execute("CREATE TABLE IF NOT EXISTS usuarios (user TEXT, pass TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS pagos (id INTEGER PRIMARY KEY, vivienda TEXT, monto REAL)")
    cur.execute("CREATE TABLE IF NOT EXISTS egresos (id INTEGER PRIMARY KEY, concepto TEXT, monto REAL)")

    cur.execute("INSERT OR IGNORE INTO usuarios VALUES ('admin','1234')")

    con.commit()
    con.close()

init_db()

@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = request.form["user"]
        password = request.form["pass"]

        con = db()
        cur = con.cursor()
        cur.execute("SELECT * FROM usuarios WHERE user=? AND pass=?", (user,password))
        data = cur.fetchone()

        if data:
            session["user"] = user
            return redirect("/dashboard")

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    con = db()
    cur = con.cursor()

    ingresos = cur.execute("SELECT IFNULL(SUM(monto),0) FROM pagos").fetchone()[0]
    egresos = cur.execute("SELECT IFNULL(SUM(monto),0) FROM egresos").fetchone()[0]

    return render_template("dashboard.html",
                           ingresos=ingresos,
                           egresos=egresos,
                           balance=ingresos-egresos)

@app.route("/pagos", methods=["GET","POST"])
def pagos():
    if request.method == "POST":
        con = db()
        cur = con.cursor()
        cur.execute("INSERT INTO pagos (vivienda,monto) VALUES (?,?)",
                    (request.form["vivienda"], request.form["monto"]))
        con.commit()

    con = db()
    data = con.execute("SELECT * FROM pagos").fetchall()
    return render_template("pagos.html", data=data)

@app.route("/egresos", methods=["GET","POST"])
def egresos():
    if request.method == "POST":
        con = db()
        cur = con.cursor()
        cur.execute("INSERT INTO egresos (concepto,monto) VALUES (?,?)",
                    (request.form["concepto"], request.form["monto"]))
        con.commit()

    con = db()
    data = con.execute("SELECT * FROM egresos").fetchall()
    return render_template("egresos.html", data=data)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

app.run(debug=True)
