import os
from flask import Flask, render_template
from dotenv import load_dotenv
from cryptography.fernet import Fernet

load_dotenv()

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

encryption_key = os.environ["ENCRYPTION_KEY"]
cipher = Fernet(encryption_key.encode())

@app.route("/")
def home():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=False)