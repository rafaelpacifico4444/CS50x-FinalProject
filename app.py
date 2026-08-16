import os
from flask import Flask
from flask_session import Session
from routes import app_bp

app = Flask(__name__)

# Troque "my_key" por uma variavel de ambiente em producao:
#   export FLASK_SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "dev_only_change_in_prod")
app.config["SESSION_PERMANENT"] = False

# Sessao server-side: a chave de cifragem NUNCA vai para o cookie do browser
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_FILE_DIR"] = "./.flask_session"
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
Session(app)

app.register_blueprint(app_bp)

if __name__ == "__main__":
    app.run(debug=True)
