from flask import Blueprint, flash, redirect, render_template, request, session
from flask import url_for
from werkzeug.security import check_password_hash, generate_password_hash
from cs50 import SQL
from datetime import datetime
from functools import wraps
import re

db = SQL("sqlite:///data.db")
app_bp = Blueprint('main', __name__)

def login_required(f): 
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect(url_for("main.login"))
        return f(*args, **kwargs)
    return decorated_function


@app_bp.route("/")
@login_required
def index():
    #validade
    add_clicked = request.args.get("add_clicked") == "true"
    date_data = db.execute("SELECT * FROM calendar WHERE user_id = ? ORDER BY pined DESC, date ASC", session["user_id"])
    goals_data = db.execute("SELECT * FROM goals WHERE user_id = ?", session["user_id"])
    remember_data = db.execute("SELECT * FROM remember WHERE user_id = ?", session["user_id"])

    safe_data = db.execute("SELECT safe_id, label FROM safe WHERE user_id = ?", session["user_id"])
    return render_template("index.html", date_data=date_data, goals_data=goals_data, remember_data=remember_data, add_clicked=add_clicked, safe_data=safe_data)






@app_bp.route("/remember", methods=["POST"])
@login_required
def remember():
    content = request.form.get("content")
    if not content:
        return render_template("error.html", error="1remember")
    db.execute("INSERT INTO remember(user_id, content) VALUES(?, ?)", session["user_id"], content)
    return redirect("/")    


@app_bp.route("/remember_add")
@login_required
def remember_add():
    return redirect("/?add_clicked=true") # TENHO QUE MUDAR TODOS OS ERROS HTML PARA ISSO E DAR UM DISPLAY DE ERRO NA PÁGINA


@app_bp.route("/remember_leave_add")
@login_required
def remember_leave_add():
    return redirect("/")
 

@app_bp.route("/delete_remember", methods=["POST"])
@login_required
def delete_remember():
    remember_id = request.form.get("remember_id")
    if not remember_id:
        return redirect("") # todo
    db.execute("DELETE FROM remember WHERE remember_id = ?", remember_id)
    return redirect("/")


    

    

@app_bp.route("/goals", methods=["GET","POST"])
@login_required
def goals():
        
    if request.method == "POST":

        title = request.form.get("title")
        content = request.form.get("content")

        if not title or not content:
            return render_template("error.html", error="1goals")
        
        db.execute("INSERT INTO goals(user_id, title, content) VALUES(?, ?, ?)", session["user_id"], title, content)

        return redirect("/")    

    else:
        return redirect("/")


@app_bp.route("/edit_goals", methods=["GET","POST"])
@login_required
def edit_goals():
        
    if request.method == "POST":

        goals_id = request.form.get("goals_id")

        if not goals_id:
            return render_template("error.html", error="1edit_goals")

        new_title = request.form.get("title")
        new_content = request.form.get("content")

        if not new_title or not new_content:
                return render_template("error.html", error="2edit_goals")
        
        db.execute("UPDATE goals SET title = ?, content = ? WHERE goals_id = ?", new_title, new_content, goals_id)

        return redirect("/")
    
    else:
        return redirect("/")


@app_bp.route("/delete_goals", methods=["POST"])
@login_required
def delete_goals():

    goals_id = request.form.get("goals_id")
    if not goals_id:
        return render_template("error.html", error="1delete_goals")
    db.execute("DELETE FROM goals WHERE goals_id = ?", goals_id)
    return redirect("/")






@app_bp.route("/calendar", methods=["POST", "GET"])
@login_required
def calendar():
    if request.method == "POST": 

        month = request.form.get("month") #validade
        day = request.form.get("day") #validade
        year = request.form.get("year") #validade

        if not month or not day or not year:
            return render_template("error.html", error="1calendar")

        your_date = f"{year}-{month.zfill(2)}-{day.zfill(2)}"


        try:
            day = int(day) # validate
        except ValueError:
            return render_template("error.html", error="1ValueErrorCalendar")
        try:
            month = int(month) # validate
        except ValueError:
            return render_template("error.html", error="2ValueErrorCalendar")
        

        if day < 1 or day > 31 or month < 1 or month > 12:
            return render_template("error.html", error="2calendar")
        
        content = request.form.get("content")
        
        if not content:
            return render_template("error.html", error="1pin_calendar")

        db.execute("INSERT INTO calendar (user_id, date, content) VALUES(?, ?, ?)", session["user_id"], your_date, content)
   
        return redirect("/")

    else:
        newdate = datetime.now()
        date = newdate.strftime("%m-%d-%Y")

        return render_template("calendar.html", date=date)


@app_bp.route("/leave_calendar", methods=["POST"])
@login_required
def leave_calendar():
    return redirect("/")


@app_bp.route("/delete_calendar", methods=["POST"])
@login_required
def delete_calendar():

    pin_id = request.form.get("pin_id")

    if not pin_id:
        return redirect("/") #fix
    
    db.execute("DELETE FROM calendar WHERE pin_id = ?", pin_id)

    return redirect("/")


@app_bp.route("/pin_calendar", methods=["POST"])
@login_required
def pin_calendar():

    pin_id = request.form.get("pin_id")
    
    if not pin_id:
        return render_template("error.html", error="1pin_calendar")

    # Busca o item específico
    rows = db.execute("SELECT pined FROM calendar WHERE pin_id = ?", pin_id)
    
    if len(rows) != 1:
        return render_template("error.html", error="2pin_calendar")
    
    if rows[0]["pined"] == 1:
        db.execute("UPDATE calendar SET pined = ? WHERE pin_id = ?", 0, pin_id)
        return redirect("/")

    db.execute("UPDATE calendar SET pined = ? WHERE pin_id = ?", 1, pin_id)

    return redirect("/")






def strong_password(senha: str) -> bool:

    if not re.search(r'\d', senha):
        return "Number missing"
    
    if not re.search(r'[A-Z]', senha):
        return "Uppercase missing"

    if not re.search(r'(?![<>"\'&;\\#])\W', senha):
        return "Symbol missing"

    if len(senha) < 8:
        return "At least 8 characters"
        
    if re.search(r'[<>"\'&;\\#]', senha):
        return "Dangerous character found"

    return True

@app_bp.route("/register", methods=["POST", "GET"])
def register(): 
    if request.method == "POST":

        user_name = request.form.get("user_name")
        ps = request.form.get("password")
        ps_cf = request.form.get("password_cf")

        if not user_name or not ps or not ps_cf:
            return render_template("register.html", error="Missing information")
        if ps != ps_cf:
            return render_template("register.html", error="Passwords don't match")

        strong_pass = strong_password(ps)
        if strong_pass != True:
            return render_template("register.html", error=strong_pass)

        hash = generate_password_hash(ps)

        try:
            db.execute("INSERT INTO users (user_name, hash) VALUES(?, ?)", user_name, hash)
        except ValueError:
            return render_template("register.html", error="Name already exists")

        return redirect("/login")

    else:
        return render_template("register.html")
    

@app_bp.route("/login", methods=["POST", "GET"])
def login():
    if request.method == "POST":

        user_name = request.form.get("user_name")
        ps = request.form.get("password")

        rows = db.execute("SELECT * FROM users WHERE user_name = ?", user_name)

        if not rows or not check_password_hash(rows[0]["hash"], ps):
            return render_template("login.html", error="Invalid username or password")

        session["user_id"] = rows[0]["id"]
        return redirect("/")
    
    else:
        return render_template("login.html")


@app_bp.route("/logout", methods=["GET"])
def logout():

    session.clear()

    return redirect("/login")











# ===========================================================================
# PASSWORD MANAGER (vault zero-knowledge)
# ===========================================================================
# A chave de cifragem e derivada da senha do usuario via Argon2id + HKDF.
# Ela NUNCA e salva em disco — so existe na sessao server-side enquanto o
# vault esta destrancado. Um dump do banco sozinho nao revela nada.
# ===========================================================================

import base64
import hashlib
import hmac
import secrets as secrets_mod
from datetime import datetime, timedelta, timezone

from argon2.low_level import hash_secret_raw, Type
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes

VAULT_LOCK_TIMEOUT = timedelta(minutes=15)


# --- helpers de derivacao de chave ---

def _stretch(password: str, salt: bytes) -> bytes:
    """Argon2id: lento de proposito, resistente a forca bruta em GPU."""
    return hash_secret_raw(
        secret=password.encode(),
        salt=salt,
        time_cost=3,
        memory_cost=64 * 1024,  # 64 MB
        parallelism=2,
        hash_len=32,
        type=Type.ID,
    )


def _derive(master: bytes, info: bytes) -> bytes:
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=info).derive(master)


def _fernet(raw_key: bytes) -> Fernet:
    return Fernet(base64.urlsafe_b64encode(raw_key))


# --- decorator: vault precisa estar destrancado ---

def vault_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        key = session.get("vault_key")
        unlocked_at = session.get("vault_unlocked_at")
        if not key or not unlocked_at:
            return redirect(url_for("main.index") + "?safe_locked=1")
        if datetime.now(timezone.utc) - datetime.fromisoformat(unlocked_at) > VAULT_LOCK_TIMEOUT:
            session.pop("vault_key", None)
            session.pop("vault_unlocked_at", None)
            return redirect(url_for("main.index") + "?safe_expired=1")
        return f(*args, **kwargs)
    return decorated


# --- rotas ---

@app_bp.route("/safe/unlock", methods=["POST"])
@login_required
def safe_unlock():
    """Verifica a senha, deriva a chave de cifragem e guarda em sessao."""
    password = request.form.get("password", "")
    user = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"])
    if not user:
        return redirect("/logout")
    user = user[0]

    # Se o usuario ainda nao tem salt (primeiro unlock), gera e salva
    salt = user.get("kdf_salt")
    if not salt:
        salt = secrets_mod.token_bytes(16)
        db.execute("UPDATE users SET kdf_salt = ? WHERE id = ?", salt, session["user_id"])
    elif isinstance(salt, str):
        salt = salt.encode("latin-1")  # compatibilidade cs50.SQL

    master = _stretch(password, salt)
    auth_key = _derive(master, b"auth")
    auth_hash = hashlib.sha256(auth_key).digest()

    # Valida contra o hash guardado no banco
    stored = user.get("kdf_auth_hash")
    if stored is None:
        # Primeiro unlock: registra o hash
        db.execute("UPDATE users SET kdf_auth_hash = ? WHERE id = ?",
                   auth_hash, session["user_id"])
    else:
        if isinstance(stored, str):
            stored = stored.encode("latin-1")
        if not hmac.compare_digest(auth_hash, stored):
            return redirect(url_for("main.index") + "?safe_error=wrong_password")

    enc_key = _derive(master, b"encrypt")
    session["vault_key"] = base64.b64encode(enc_key).decode()
    session["vault_unlocked_at"] = datetime.now(timezone.utc).isoformat()
    return redirect(url_for("main.index") + "?safe_open=1")


@app_bp.route("/safe/lock", methods=["POST"])
@login_required
def safe_lock():
    session.pop("vault_key", None)
    session.pop("vault_unlocked_at", None)
    return redirect(url_for("main.index"))


@app_bp.route("/safe/add", methods=["POST"])
@login_required
@vault_required
def safe_add():
    label = request.form.get("label", "").strip()
    secret = request.form.get("secret", "")
    if not label or not secret:
        return redirect(url_for("main.index") + "?safe_open=1&safe_error=missing")
    raw_key = base64.b64decode(session["vault_key"])
    ciphertext = _fernet(raw_key).encrypt(secret.encode())
    db.execute("INSERT INTO safe (user_id, label, ciphertext) VALUES (?, ?, ?)",
               session["user_id"], label, ciphertext)
    return redirect(url_for("main.index") + "?safe_open=1")


@app_bp.route("/safe/delete", methods=["POST"])
@login_required
@vault_required
def safe_delete():
    safe_id = request.form.get("safe_id")
    if safe_id:
        db.execute("DELETE FROM safe WHERE safe_id = ? AND user_id = ?",
                   safe_id, session["user_id"])
    return redirect(url_for("main.index") + "?safe_open=1")


@app_bp.route("/safe/reveal", methods=["POST"])
@login_required
@vault_required
def safe_reveal():
    """Devolve o segredo decifrado como JSON para o JS mostrar inline."""
    from flask import jsonify as _jsonify
    safe_id = request.form.get("safe_id")
    rows = db.execute("SELECT ciphertext FROM safe WHERE safe_id = ? AND user_id = ?",
                      safe_id, session["user_id"])
    if not rows:
        return _jsonify({"error": "not found"}), 404
    raw_key = base64.b64decode(session["vault_key"])
    ct = rows[0]["ciphertext"]
    if isinstance(ct, str):
        ct = ct.encode("latin-1")
    try:
        secret = _fernet(raw_key).decrypt(ct).decode()
    except InvalidToken:
        return _jsonify({"error": "decrypt failed"}), 500
    return _jsonify({"secret": secret})
