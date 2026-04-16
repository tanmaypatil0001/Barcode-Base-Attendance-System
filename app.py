
from flask import Flask, render_template, request, redirect, session, send_file
import pandas as pd
from datetime import datetime
import os
import mysql.connector
import smtplib
# import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
from flask import Flask, render_template, request
import pandas as pd
app = Flask(__name__)
app.secret_key = "secret123"

# USERNAME = "admin"
# PASSWORD = "0001"
USERNAME = "admin"
PASSWORD = "0001"
EMAIL = "tanmaypatil2028@gmail.com"

STUDENT_FILE = "students.csv"
ATTENDANCE_FILE = "attendance.csv"

# ---------------- MYSQL CONNECTION ----------------
# db = mysql.connector.connect(
#     host="ballast.proxy.rlwy.net",
#     user="root",
#     password="PNEsYDfEWZWBYVjALhXwiaZOCkyyinNu",
#     database="railway",
#     port=40699
# )

# # cursor = db.cursor()
# try:
#     db = mysql.connector.connect(
#         host="ballast.proxy.rlwy.net",
#         user="root",
#         password="PNEsYDfEWZWBYVjALhXwiaZOCkyyinNu",
#         database="railway",
#         port=40699
#     )

#     cursor = db.cursor()

#     cursor.execute(
#         "INSERT INTO attendance (student_id,name,course,date,time) VALUES (%s,%s,%s,%s,%s)",
#         (student_id, name, course, date, time)
#     )

#     db.commit()
#     cursor.close()
#     db.close()

# except Exception as e:
#     print("DB Error:", e)

# cursor.execute("""
# CREATE TABLE IF NOT EXISTS students (
#     student_id VARCHAR(50) PRIMARY KEY,
#     name VARCHAR(100),
#     course VARCHAR(100),
#     email VARCHAR(100)
# )
# """)

# cursor.execute("""
# CREATE TABLE IF NOT EXISTS attendance (
#     id INT AUTO_INCREMENT PRIMARY KEY,
#     student_id VARCHAR(50),
#     name VARCHAR(100),
#     course VARCHAR(100),
#     date DATE,
#     time TIME
# )
# """)

# db.commit()
# print("✅ Connected to MySQL successfully!")
db = mysql.connector.connect(
    host="ballast.proxy.rlwy.net",
    user="root",
    password="PNEsYDfEWZWBYVjALhXwiaZOCkyyinNu",
    database="railway",
    port=40699
)

cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100),
    course VARCHAR(100),
    email VARCHAR(100)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(50),
    name VARCHAR(100),
    course VARCHAR(100),
    date DATE,
    time TIME
)
""")

db.commit()
print("✅ Connected to MySQL successfully!")
# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")


# Prediction

@app.route("/predict_attendance", methods=["GET","POST"])
def predict_attendance():

    if request.method == "POST":

        student_id = request.form["student_id"]
        from_date = request.form["from_date"]
        to_date = request.form["to_date"]

        students = pd.read_csv(STUDENT_FILE)
        attendance = pd.read_csv(ATTENDANCE_FILE)

        if student_id not in students["student_id"].values:
            return "Student not found"

        student = students[students["student_id"] == student_id].iloc[0]
        name = student["name"]

        # filtered = attendance[
        #     (attendance["date"] >= from_date) &
        #     (attendance["date"] <= to_date)
        # ]
        filtered = attendance[
            (attendance["date"] >= from_date) &
            (attendance["date"] <= to_date)
        ]

# total lecture days conducted
        total_classes = filtered["date"].drop_duplicates().shape[0]

# days student attended
        present_classes = filtered[
            filtered["student_id"] == student_id
        ]["date"].drop_duplicates().shape[0]

        percentage = (present_classes / total_classes * 100) if total_classes > 0 else 0

        # required = (0.75 * total_classes) - present_classes
        # if required < 0:
        #     required = 0

        # can_skip = present_classes - (0.75 * total_classes)
        # if can_skip < 0:
        #     can_skip = 0

        target = 0.75

        if percentage < 75:
            required = ((target * total_classes) - present_classes) / (1 - target)
            required = int(required) + 1
            can_skip = 0
        else:
            can_skip = int((present_classes - target * total_classes) / target)
            required = 0

        return render_template(
            "prediction_result.html",
            name=name,
            student_id=student_id,
            percentage=round(percentage,2),
            required=int(required),
            can_skip=int(can_skip),
            from_date=from_date,
            to_date=to_date
        )

    return render_template("prediction.html")


@app.route("/attendance_trend", methods=["GET","POST"])
def attendance_trend():

    if request.method == "POST":

        student_id = request.form["student_id"]

        students = pd.read_csv(STUDENT_FILE)
        attendance = pd.read_csv(ATTENDANCE_FILE)

        if student_id not in students["student_id"].values:
            return "Student not found"

        student = students[students["student_id"] == student_id].iloc[0]
        name = student["name"]

        attendance["date"] = pd.to_datetime(attendance["date"])

        # all lecture days
        lecture_days = sorted(attendance["date"].unique())

        present = 0
        total = 0

        percentages = []
        dates = []

        for d in lecture_days:

            total += 1

            if ((attendance["student_id"] == student_id) & (attendance["date"] == d)).any():
                present += 1

            percentage = (present / total) * 100

            percentages.append(percentage)
            dates.append(d)

        # create graph
        plt.figure()
        plt.plot(dates, percentages, marker='o')
        plt.xlabel("Date")
        plt.ylabel("Attendance %")
        plt.title(f"Attendance Trend for {name}")
        plt.xticks(rotation=45)

        graph_path = f"static/trend_{student_id}.png"
        plt.savefig(graph_path)
        plt.close()

        return render_template("trend_result.html",
                               name=name,
                               student_id=student_id,
                               graph=graph_path)

    return render_template("trend.html")
# ---------------- LOGIN ----------------

import random

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == USERNAME and password == PASSWORD:

            # generate OTP
            otp = str(random.randint(100000,999999))

            # store OTP in session
            session["otp"] = otp

            # send OTP to email
            send_otp(otp)

            # go to OTP verification page
            return redirect("/verify")

        else:
            return "Invalid Username or Password"

    return render_template("login.html")
# @app.route("/login", methods=["GET", "POST"])
# def login():
#     if request.method == "POST":
#         username = request.form["username"]
#         password = request.form["password"]

#         if username == USERNAME and password == PASSWORD:
#             session["admin"] = True
#             return redirect("/dashboard")
#         else:
#             return "Invalid Username or Password"

#     return render_template("login.html")

# # # ---------------- SEND OTP ----------------
def send_otp(otp):

    sender_email = "tanmaypatil2028@gmail.com"
    sender_password = "ybbk zteh odzj fygc"

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()

    server.login(sender_email, sender_password)

    message = f"Your login OTP is {otp}"

    server.sendmail(sender_email, EMAIL, message)

    server.quit()


# ---------------- VERIFY OTP ----------------
@app.route("/verify", methods=["GET", "POST"])
def verify():

    if request.method == "POST":

        user_otp = request.form["otp"]

        if user_otp == session.get("otp"):
            session["admin"] = True
            return redirect("/dashboard")
        else:
            return "Invalid OTP"

    return render_template("verify.html")


# ---------------- ADD STUDENT ----------------
# @app.route("/add_student", methods=["GET", "POST"])
# def add_student():
#     if "admin" not in session:
#         return redirect("/login")

#     if request.method == "POST":
#         student_id = request.form["student_id"]
#         name = request.form["name"]
#         course = request.form["course"]
#         email = request.form["email"]

#         # CSV backup
#         if not os.path.exists(STUDENT_FILE):
#             pd.DataFrame(columns=["student_id","name","course","email"]).to_csv(STUDENT_FILE, index=False)

#         df = pd.read_csv(STUDENT_FILE)

#         if student_id in df["student_id"].values:
#             return "⚠️ Student already exists"

#         pd.DataFrame([[student_id,name,course,email]],
#                      columns=["student_id","name","course","email"]).to_csv(STUDENT_FILE, mode="a", header=False, index=False)

#         # MySQL
#         try:
#             cursor.execute(
#                 "INSERT INTO students (student_id, name, course, email) VALUES (%s,%s,%s,%s)",
#                 (student_id,name,course,email)
#             )
#             # db.commit()
#             try:
#                 db = mysql.connector.connect(
#                     host="ballast.proxy.rlwy.net",
#                     user="root",
#                     password="PNEsYDfEWZWBYVjALhXwiaZOCkyyinNu",
#                     database="railway",
#                     port=40699
#                 )

#             cursor = db.cursor()

#             cursor.execute(
#         "INSERT INTO students (student_id, name, course, email) VALUES (%s,%s,%s,%s)",
#         (student_id, name, course, email)
#         )

#             db.commit()
#             cursor.close()
#             db.close()

# except Exception as e:
#     print("DB Error:", e)
#         except:
#             pass

#         return redirect("/dashboard")

#     return render_template("add_student.html")

@app.route("/add_student", methods=["GET", "POST"])
def add_student():
    if "admin" not in session:
        return redirect("/login")

    if request.method == "POST":
        student_id = request.form["student_id"]
        name = request.form["name"]
        course = request.form["course"]
        email = request.form["email"]

        if not os.path.exists(STUDENT_FILE):
            pd.DataFrame(columns=["student_id","name","course","email"]).to_csv(STUDENT_FILE, index=False)

        df = pd.read_csv(STUDENT_FILE)

        if student_id in df["student_id"].values:
            return "⚠️ Student already exists"

        pd.DataFrame([[student_id,name,course,email]],
                     columns=["student_id","name","course","email"]).to_csv(STUDENT_FILE, mode="a", header=False, index=False)

        # FIXED MySQL
        try:
            db = mysql.connector.connect(
                host="ballast.proxy.rlwy.net",
                user="root",
                password="PNEsYDfEWZWBYVjALhXwiaZOCkyyinNu",
                database="railway",
                port=40699
            )
            cursor = db.cursor()

            cursor.execute(
                "INSERT INTO students (student_id, name, course, email) VALUES (%s,%s,%s,%s)",
                (student_id,name,course,email)
            )

            db.commit()
            cursor.close()
            db.close()

        except Exception as e:
            print("DB Error:", e)

        return redirect("/dashboard")

    return render_template("add_student.html")

# ---------------- SCAN ----------------
@app.route("/scan_page")
def scan_page():
    return render_template("scan.html")

@app.route("/scan", methods=["POST"])
def scan():
    student_id = request.form.get("student_id")
    return mark_attendance(student_id)

# ---------------- MARK ATTENDANCE ----------------
def mark_attendance(student_id):
    df = pd.read_csv(STUDENT_FILE)

    if student_id not in df["student_id"].values:
        return "❌ Student Not Found"

    student = df[df["student_id"] == student_id].iloc[0]

    name = student["name"]
    course = student["course"]

    date = datetime.now().strftime("%Y-%m-%d")
    time = datetime.now().strftime("%H:%M:%S")

    if not os.path.exists(ATTENDANCE_FILE):
        pd.DataFrame(columns=["student_id","name","course","date","time"]).to_csv(ATTENDANCE_FILE,index=False)

    attendance = pd.read_csv(ATTENDANCE_FILE)

    if ((attendance["student_id"]==student_id) & (attendance["date"]==date)).any():
        return f"⚠️ {name} already marked today"

    pd.DataFrame([[student_id,name,course,date,time]],
                 columns=["student_id","name","course","date","time"]).to_csv(ATTENDANCE_FILE, mode="a", header=False, index=False)

    # MySQL insert
    cursor.execute(
        "INSERT INTO attendance (student_id,name,course,date,time) VALUES (%s,%s,%s,%s,%s)",
        (student_id,name,course,date,time)
    )
    db.commit()

    return f"✅ Attendance Marked for {name}"

# ---------------- DASHBOARD ----------------
@app.route("/dashboard", methods=["GET","POST"])
def dashboard():
    if "admin" not in session:
        return redirect("/login")

    selected_date = request.form.get("date") or datetime.now().strftime("%Y-%m-%d")

    students = pd.read_csv(STUDENT_FILE) if os.path.exists(STUDENT_FILE) else pd.DataFrame()
    attendance = pd.read_csv(ATTENDANCE_FILE) if os.path.exists(ATTENDANCE_FILE) else pd.DataFrame()

    day = attendance[attendance["date"]==selected_date]

    return render_template("dashboard.html",
        records=day.to_dict(orient="records"),
        students=students.to_dict(orient="records"),
        selected_date=selected_date,
        total_students=len(students),
        present_count=len(day),
        absent_count=len(students)-len(day)
    )

# ---------------- 75% ATTENDANCE ----------------
def calculate_attendance(start_date, end_date):
    results = []

    cursor.execute("SELECT student_id,name,email FROM students")
    students = cursor.fetchall()

    for s in students:
        sid,name,email = s

        cursor.execute("SELECT COUNT(DISTINCT date) FROM attendance WHERE date BETWEEN %s AND %s",(start_date,end_date))
        total = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM attendance WHERE student_id=%s AND date BETWEEN %s AND %s",(sid,start_date,end_date))
        present = cursor.fetchone()[0]

        percent = (present/total)*100 if total>0 else 0

        results.append({
            "student_id":sid,
            "name":name,
            "email":email,
            "percentage":round(percent,2)
        })

    return results

def send_warning_email(to_email,name,percentage):
    try:
        server = smtplib.SMTP("smtp.gmail.com",587)
        server.starttls()
        server.login("tanmaypatil2028@gmail.com","ybbk zteh odzj fygc")

        msg=f"""Subject: Attendance Warning

Dear {name},
Your attendance is {percentage}% (below 75%).
Please attend classes regularly.
"""

        server.sendmail("your_email@gmail.com",to_email,msg)
        server.quit()
    except Exception as e:
        print("Email error:",e)

@app.route("/check_attendance", methods=["GET","POST"])
def check_attendance():
    if "admin" not in session:
        return redirect("/login")

    if request.method=="POST":
        start = request.form["from_date"]
        end = request.form["to_date"]

        results=calculate_attendance(start,end)

        for s in results:
            if s["percentage"]<75:
                if s["email"]:
                    send_warning_email(s["email"],s["name"],s["percentage"])
                else:
                    print(s["name"],"below 75%")

        return render_template("result.html",results=results)

    return render_template("check_attendance.html")


@app.route("/send_warning", methods=["POST"])
def send_warning():
    from_date = request.form["from_date"]
    to_date = request.form["to_date"]

    students = pd.read_csv(STUDENT_FILE)
    attendance = pd.read_csv(ATTENDANCE_FILE)

    total_days = attendance[
        (attendance["date"] >= from_date) &
        (attendance["date"] <= to_date)
    ]["date"].nunique()

    for _, s in students.iterrows():
        sid = s["student_id"]
        name = s["name"]
        email = s["email"]

        present_days = attendance[
            (attendance["student_id"] == sid) &
            (attendance["date"] >= from_date) &
            (attendance["date"] <= to_date)
        ]["date"].nunique()

        percentage = (present_days / total_days * 100) if total_days > 0 else 0

        if percentage < 75:
            try:
                send_email(email, name, percentage)
                print(f"{name} email sent")
            except Exception as e:
                print("Email error:", e)

    return "✅ Warning Emails Sent!"


# ---------------- DOWNLOAD EXCEL ----------------
@app.route("/download_excel/<selected_date>")
def download_excel(selected_date):
    if "admin" not in session:
        return redirect("/login")

    attendance_df = pd.read_csv(ATTENDANCE_FILE) if os.path.exists(ATTENDANCE_FILE) else pd.DataFrame()

    day_attendance = attendance_df[attendance_df["date"] == selected_date]

    file_name = f"Attendance_{selected_date}.xlsx"
    day_attendance.to_excel(file_name, index=False)

    return send_file(file_name, as_attachment=True)
# ---------------- DOWNLOAD PDF ----------------
@app.route("/download_pdf/<selected_date>")
def download_pdf(selected_date):
    if "admin" not in session:
        return redirect("/login")

    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import pagesizes

    students_df = pd.read_csv(STUDENT_FILE) if os.path.exists(STUDENT_FILE) else pd.DataFrame()
    attendance_df = pd.read_csv(ATTENDANCE_FILE) if os.path.exists(ATTENDANCE_FILE) else pd.DataFrame()

    total_students = len(students_df)
    day_attendance = attendance_df[attendance_df["date"] == selected_date]
    present_count = len(day_attendance)
    absent_count = total_students - present_count

    file_name = f"Attendance_{selected_date}.pdf"
    doc = SimpleDocTemplate(file_name, pagesize=pagesizes.A4)
    elements = []

    styles = getSampleStyleSheet()

    elements.append(Paragraph(f"Attendance Report - {selected_date}", styles["Title"]))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(f"Total Students: {total_students}", styles["Normal"]))
    elements.append(Paragraph(f"Present: {present_count}", styles["Normal"]))
    elements.append(Paragraph(f"Absent: {absent_count}", styles["Normal"]))
    elements.append(Spacer(1, 12))

    data = [["ID", "Name", "Course", "Time"]]

    for _, row in day_attendance.iterrows():
        data.append([row["student_id"], row["name"], row["course"], row["time"]])

    table = Table(data)
    table.setStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('GRID', (0,0), (-1,-1), 1, colors.black)
    ])

    elements.append(table)
    doc.build(elements)

    return send_file(file_name, as_attachment=True)


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True, port=10000)




