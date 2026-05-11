from flask import Flask, render_template, request, redirect, session, url_for
import pandas as pd

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB

app = Flask(__name__)

# Secret Key
app.secret_key = "phishing_secret"

# Dashboard Data
total_scans = 0
safe_count = 0
phishing_count = 0

history = []

# Load Dataset
data = pd.read_csv("dataset.csv")

# Machine Learning Setup
x = data["url"]
y = data["label"]

cv = CountVectorizer()

x = cv.fit_transform(x)

x_train, x_test, y_train, y_test = train_test_split(
    x,
    y,
    test_size=0.2,
    random_state=42
)

model = MultinomialNB()

model.fit(x_train, y_train)

# LOGIN PAGE
@app.route("/", methods=["GET", "POST"])
def login():

    error = ""

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "1234":

            session["user"] = username

            return redirect(url_for("dashboard"))

        else:
            error = "Invalid Username or Password"

    return render_template(
        "login.html",
        error=error
    )

# DASHBOARD
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    if "user" not in session:
        return redirect(url_for("login"))

    global total_scans
    global safe_count
    global phishing_count
    global history

    prediction = ""
    confidence = ""

    if request.method == "POST":

        total_scans += 1

        url = request.form["url"]

        data_input = cv.transform([url])

        result = model.predict(data_input)

        probability = model.predict_proba(data_input)

        confidence_score = round(
            max(probability[0]) * 100,
            2
        )

        confidence = f"Confidence Score: {confidence_score}%"

        if result[0] == 1:

            phishing_count += 1

            prediction = "⚠ Phishing Website Detected"

        else:

            safe_count += 1

            prediction = "✅ Safe Website"

        history.insert(0, {
            "url": url,
            "result": prediction
        })

        history = history[:10]

    return render_template(
        "index.html",
        prediction=prediction,
        confidence=confidence,
        total_scans=total_scans,
        safe_count=safe_count,
        phishing_count=phishing_count,
        history=history
    )

# LOGOUT
@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)