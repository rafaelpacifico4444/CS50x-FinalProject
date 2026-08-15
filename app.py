from flask import Flask, flash, redirect, render_template, request, session
from routes import app_bp

app = Flask(__name__)

# Session configuration
app.config["SECRET_KEY"] = "my_key"
app.config["SESSION_PERMANENT"] = False

app.register_blueprint(app_bp)


if __name__ == "__main__":
    app.run(debug=True)