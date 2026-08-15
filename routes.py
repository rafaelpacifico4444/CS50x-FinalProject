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

    return render_template("index.html", date_data=date_data, goals_data=goals_data, remember_data=remember_data, add_clicked=add_clicked)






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







