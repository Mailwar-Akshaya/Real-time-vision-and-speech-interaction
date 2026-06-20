from flask import Flask, render_template, request, redirect, session, jsonify
import json
import os
import requests

app = Flask(__name__)
app.secret_key = "vision_speak_secret"

USERS_FILE = "users.json"

if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, "w") as f:
        json.dump({}, f)


# ---------------- AUTH ----------------

@app.route("/")
def home():
    return redirect("/login")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        with open(USERS_FILE, "r") as f:
            users = json.load(f)

        if username in users:
            return "User already exists!"

        users[username] = password

        with open(USERS_FILE, "w") as f:
            json.dump(users, f)

        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        with open(USERS_FILE, "r") as f:
            users = json.load(f)

        if username in users and users[username] == password:
            session["user"] = username
            return redirect("/dashboard")

        return "Invalid credentials!"

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")
    return render_template("dashboard.html")


# ---------------- AI ROUTE ----------------

@app.route("/ask_ai", methods=["POST"])
def ask_ai():
    try:
        data = request.json
        image_data = data["image"]
        prompt = data["prompt"]

        image_base64 = image_data.split(",")[1]

        payload = {
            "model": "llava",
            "prompt": prompt,
            "images": [image_base64],
            "stream": False
        }

        response = requests.post("http://localhost:11434/api/generate", json=payload)

        print("Ollama raw response text:", response.text)  # <== DEBUG PRINT

        result = response.json()

        # Use get() with default message so no KeyError happens
        return jsonify({
            "response": result.get("response", "No 'response' key in Ollama response")
        })

    except Exception as e:
        print("ERROR in ask_ai:", e)
        return jsonify({"response": "Server error occurred."})


if __name__ == "__main__":
    app.run(debug=True)