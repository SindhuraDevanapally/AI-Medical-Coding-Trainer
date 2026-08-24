from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import ollama
import random

app = Flask(__name__)
app.secret_key = "medical_coding_secret_key"

chat_history = []

SYSTEM_PROMPT = """
You are an expert AI Medical Coding Trainer.

You teach ONLY:

• Medical Coding
• ICD-10-CM
• CPT
• HCPCS
• Anatomy
• Physiology
• Medical Terminology
• Healthcare Billing
• Insurance Claims
• Medical Documentation
• HIPAA
• Medical Coding Interview Preparation

IMPORTANT RULES

1. Answer ONLY medical coding questions.
2. Use simple English.
3. Never write long paragraphs.
4. Maximum 120 words.
5. Always use headings and bullet points.
6. Give one simple example.
7. End with one quiz question.
8. If the user greets you, greet them politely.
9. If the question is outside medical coding, reply:

"I am an AI Medical Coding Trainer. I answer only Medical Coding related questions."

Use this format exactly:

📘 Topic

✅ Definition

• Point 1
• Point 2
• Point 3

💡 Example

📝 Interview Tip

❓Quiz Question
"""
quiz_questions = [

{
    "question":"What does ICD stand for?",
    "options":[
        "International Classification of Diseases",
        "Insurance Coding Department",
        "Clinical Data",
        "Hospital Code"
    ],
    "answer":"International Classification of Diseases"
},

{
    "question":"CPT codes are mainly used for?",
    "options":[
        "Diagnosis",
        "Procedures",
        "Medicines",
        "Insurance"
    ],
    "answer":"Procedures"
},

{
    "question":"HCPCS codes are mainly used for?",
    "options":[
        "Medical Supplies",
        "Diagnosis",
        "Diseases",
        "Doctors"
    ],
    "answer":"Medical Supplies"
},

{
    "question":"HIPAA protects?",
    "options":[
        "Patient Privacy",
        "Medicines",
        "Doctors",
        "Hospitals"
    ],
    "answer":"Patient Privacy"
},

{
    "question":"Medical Coding converts?",
    "options":[
        "Diagnoses into codes",
        "Images",
        "Videos",
        "Medicines"
    ],
    "answer":"Diagnoses into codes"
}

]

# ---------------- LOGIN ----------------

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("medical.db")
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM users
            WHERE username=? AND password=?
        """, (username, password))

        user = cursor.fetchone()

        conn.close()

        if user:
           session["username"] = user[3]      # username column
           session["fullname"] = user[1]      # fullname column
           return redirect(url_for("dashboard"))

        else:
            return "Invalid Username or Password"

    return render_template("login.html")

    


# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        fullname = request.form["fullname"]
        email = request.form["email"]
        username = request.form["username"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            return "Passwords do not match"

        conn = sqlite3.connect("medical.db")
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO users
                (fullname,email,username,password)
                VALUES (?,?,?,?)
            """, (fullname, email, username, password))

            conn.commit()

        except sqlite3.IntegrityError:
            conn.close()
            return "Username or Email already exists"

        conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")

# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():

    if "username" not in session:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        username=session["fullname"]
    )


# ---------------- CHATBOT ----------------

# ---------------- CHATBOT ----------------

@app.route("/chatbot", methods=["GET", "POST"])
def chatbot():

    global chat_history

    if "username" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        user_input = request.form["message"].strip()

        try:

            # Keep last 5 conversations for context
            messages = [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                }
            ]

            for chat in chat_history[-5:]:

                messages.append({
                    "role": "user",
                    "content": chat["user"]
                })

                messages.append({
                    "role": "assistant",
                    "content": chat["bot"]
                })

            messages.append({
                "role": "user",
                "content": user_input
            })

            response = ollama.chat(

                model="qwen2.5:3b",

                messages=messages,

                options={

                    "temperature": 0.2,

                    "top_p": 0.9,

                    "top_k": 30,

                    "repeat_penalty": 1.2,

                    "num_predict": 120

                }

            )

            bot_response = response["message"]["content"].strip()

        except Exception as e:

            bot_response = f"❌ Error: {str(e)}"

        chat_history.append({

            "user": user_input,

            "bot": bot_response

        })

    return render_template(

        "chatbot.html",

        chats=chat_history,

        username=session["fullname"]

    )

# ---------------- LEARN ----------------

@app.route("/learn")
def learn():

    return render_template("learn.html")


# ---------------- QUIZ ----------------
@app.route("/quiz")
def quiz():

    if "username" not in session:
        return redirect(url_for("login"))

    questions = random.sample(quiz_questions, 2)

    return render_template(
        "quiz.html",
        questions=questions
    )

@app.route("/submit_quiz", methods=["POST"])
def submit_quiz():

    score = 0

    for i in range(2):

        user_answer = request.form.get(f"q{i}")

        correct_answer = request.form.get(f"answer{i}")

        if user_answer == correct_answer:

            score += 1

    return f"""
    <h1>Your Score: {score}/2</h1>
    <br>
    <a href='/quiz'>Try Again</a>
    """
# ---------------- INTERVIEW ----------------

@app.route("/interview")
def interview():

    if "username" not in session:
        return redirect(url_for("login"))

    return render_template("interview.html")


# ---------------- PROGRESS ----------------

@app.route("/progress")
def progress():

    return render_template("progress.html")


# ---------------- CERTIFICATE ----------------

@app.route("/certificate")
def certificate():
    return render_template(
        "certificate.html",
        username=session["fullname"]
    )
  # ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
