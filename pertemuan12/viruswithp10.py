import os
import sqlite3
from flask import Flask, redirect, request, session, render_template_string

app = Flask(__name__)
app.secret_key = "secure_demo_key"

DB_PATH = os.path.join(os.path.dirname(__file__), "database.db")

# ================= DATABASE =================
def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    with conn() as c:
        cur = c.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS user(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS time_line(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            content TEXT
        )
        """)
        c.commit()

def seed():
    with conn() as c:
        cur = c.cursor()
        cur.executemany(
            "INSERT OR IGNORE INTO user(username,password) VALUES(?,?)",
            [("alice","123"),("bob","123")]
        )
        c.commit()

def auth(u,p):
    with conn() as c:
        cur = c.cursor()
        cur.execute("SELECT * FROM user WHERE username=? AND password=?", (u,p))
        r = cur.fetchone()
        return dict(r) if r else None

def get_all():
    with conn() as c:
        cur = c.cursor()
        cur.execute("SELECT * FROM time_line ORDER BY id DESC")
        return [dict(r) for r in cur.fetchall()]

def add(uid, content):
    with conn() as c:
        cur = c.cursor()
        cur.execute("INSERT INTO time_line(user_id,content) VALUES(?,?)", (uid,content))
        c.commit()

def delete(uid, tid):
    with conn() as c:
        cur = c.cursor()
        cur.execute("DELETE FROM time_line WHERE user_id=? AND id=?", (uid,tid))
        c.commit()

# ================= TERMINAL VIRUS SIMULATION =================
def virus_banner():
    print("\n==============================")
    print(" ☠ YOU HAVE BEEN INFECTED ☠ ")
    print(" STATUS : SYSTEM COMPROMISED ")
    print("==============================\n")

@app.before_request
def runtime_warning():
    print("[WARNING] infected system running...")

# ================= HOME UI =================
@app.route("/")
def home():
    if "uid" not in session:
        return redirect("/login")

    data = get_all()

    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
<title>Dashboard</title>

<style>
body{
    margin:0;
    font-family: Arial;
    background:#f4f6f9;
}

.nav{
    background:#111827;
    color:white;
    padding:15px;
    display:flex;
    justify-content:space-between;
}

.container{
    max-width:800px;
    margin:30px auto;
}

.card{
    background:white;
    padding:20px;
    border-radius:12px;
    box-shadow:0 4px 12px rgba(0,0,0,0.1);
    margin-bottom:15px;
}

input{
    padding:10px;
    width:70%;
    border:1px solid #ddd;
    border-radius:8px;
}

button{
    padding:10px 15px;
    background:#2563eb;
    color:white;
    border:none;
    border-radius:8px;
    cursor:pointer;
}

.item{
    padding:10px;
    border-bottom:1px solid #eee;
}
</style>

</head>
<body>

<div class="nav">
    <div>WEB DASHBOARD</div>
    <div>{{user}}</div>
</div>

<div class="container">

    <div class="card">
        <form method="POST" action="/create">
            <input name="content" placeholder="Tulis data...">
            <button>Add</button>
        </form>
    </div>

    <div class="card">
        <h3>Data</h3>
        {% for i in data %}
            <div class="item">{{i.content}}</div>
        {% endfor %}
    </div>

</div>

</body>
</html>
""", user=session["username"], data=data)

# ================= LOGIN =================
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = auth(request.form["username"], request.form["password"])
        if u:
            session["uid"] = u["id"]
            session["username"] = u["username"]
            return redirect("/")
        return "Login gagal"

    return """
    <form method="post">
        <input name="username">
        <input name="password" type="password">
        <button>login</button>
    </form>
    """

# ================= CREATE (PANIC MODE UI) =================
@app.route("/create", methods=["POST"])
def create():
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>

<style>
body{
    margin:0;
    overflow:hidden;
    font-family:monospace;
}

.bg{
    position:fixed;
    width:100%;
    height:100%;
    background:radial-gradient(circle, #2b0000, black);
    animation:pulse 0.25s infinite;
}

@keyframes pulse{
    0%{opacity:0.3;}
    50%{opacity:0.9;}
    100%{opacity:0.3;}
}

.shake{
    animation:shake 0.1s infinite;
}

@keyframes shake{
    0%{transform:translate(2px,2px);}
    50%{transform:translate(-2px,-2px);}
    100%{transform:translate(2px,2px);}
}

.box{
    position:absolute;
    top:50%;
    left:50%;
    transform:translate(-50%,-50%);
    text-align:center;
    color:#ff1a1a;
    background:rgba(0,0,0,0.85);
    padding:30px;
    border:2px solid red;
    box-shadow:0 0 50px red;
    border-radius:12px;
}

.glitch{
    font-size:26px;
    animation:glitch 0.2s infinite;
}

@keyframes glitch{
    0%{transform:skew(0deg);}
    25%{transform:skew(10deg);}
    50%{transform:skew(-10deg);}
    75%{transform:skew(5deg);}
    100%{transform:skew(0deg);}
}

.skull{
    position:fixed;
    font-size:40px;
    opacity:0.7;
    animation:fall 2s linear infinite, shake 0.2s infinite;
}

@keyframes fall{
    0%{transform:translateY(-100px);}
    100%{transform:translateY(110vh);}
}
</style>

</head>

<body class="shake">

<div class="bg"></div>

<div class="skull" style="left:10%">💀</div>
<div class="skull" style="left:25%">💀</div>
<div class="skull" style="left:40%">💀</div>
<div class="skull" style="left:60%">💀</div>
<div class="skull" style="left:80%">💀</div>

<div class="box">
    <div class="glitch">☠ YOU HAVE BEEN INFECTED ☠</div>
    <h2>DATA REJECTED</h2>
    <p>SECURITY BLOCK ACTIVE</p>
    <p style="color:white;">Returning...</p>
</div>

<script>
setTimeout(() => {
    window.location = "/";
}, 2000);
</script>

</body>
</html>
""")

# ================= RUN =================
if __name__ == "__main__":
    init_db()
    seed()

    # terminal banner (sekali saat start)
    virus_banner()

    app.run(debug=True)