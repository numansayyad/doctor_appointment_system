from flask import Flask, render_template, request, redirect, url_for, session, flash
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from bson.objectid import ObjectId
from datetime import datetime

# ------------------ App Setup ------------------ #
app = Flask(__name__)
app.secret_key = "supersecretkey"

# ------------------ MongoDB Setup ------------------ #
client = MongoClient("mongodb://localhost:27017/")
db = client["doctor_appointment"]
users_collection = db["users"]
doctors_collection = db["doctors"]
appointments_collection = db["appointments"]

# ------------------ Sample Doctors ------------------ #
if doctors_collection.count_documents({}) == 0:
    sample_doctors = [
        {
            "name": "Dr. Rohit Sharma",
            "specialization": "Cardiologist",
            "fee": 500,
            "username": "rohit",
            "password": generate_password_hash("123456"),
            "availability": {
                "Monday": ["09:00", "12:00"],
                "Tuesday": ["10:00", "13:00"],
                "Wednesday": "Unavailable",
                "Thursday": ["14:00", "17:00"],
                "Friday": ["09:00", "12:00"],
                "Saturday": "Unavailable",
                "Sunday": "Unavailable"
            }
        },
        {
            "name": "Dr. Rajesh Patel",
            "specialization": "Dermatologist",
            "fee": 400,
            "username": "rajesh",
            "password": generate_password_hash("123456"),
            "availability": {
                "Monday": "Unavailable",
                "Tuesday": ["09:30", "12:30"],
                "Wednesday": ["11:00", "14:00"],
                "Thursday": "Unavailable",
                "Friday": ["15:00", "18:00"],
                "Saturday": ["10:00", "13:00"],
                "Sunday": "Unavailable"
            }
        },
        {
            "name": "Dr. Anjali Mehta",
            "specialization": "Pediatrician",
            "fee": 450,
            "username": "anjali",
            "password": generate_password_hash("123456"),
            "availability": {
                "Monday": ["09:00", "12:00"],
                "Tuesday": "Unavailable",
                "Wednesday": ["10:00", "13:00"],
                "Thursday": ["15:00", "18:00"],
                "Friday": "Unavailable",
                "Saturday": ["11:00", "14:00"],
                "Sunday": "Unavailable"
            }
        },
        {
            "name": "Dr. Sameer Khan",
            "specialization": "Orthopedic",
            "fee": 600,
            "username": "sameer",
            "password": generate_password_hash("123456"),
            "availability": {
                "Monday": ["10:00", "13:00"],
                "Tuesday": ["14:00", "17:00"],
                "Wednesday": "Unavailable",
                "Thursday": ["09:00", "12:00"],
                "Friday": ["10:00", "13:00"],
                "Saturday": "Unavailable",
                "Sunday": "Unavailable"
            }
        },
        {
            "name": "Dr. Neha Verma",
            "specialization": "Gynecologist",
            "fee": 550,
            "username": "neha",
            "password": generate_password_hash("123456"),
            "availability": {
                "Monday": "Unavailable",
                "Tuesday": ["11:00", "14:00"],
                "Wednesday": ["09:00", "12:00"],
                "Thursday": "Unavailable",
                "Friday": ["15:00", "18:00"],
                "Saturday": ["09:30", "12:30"],
                "Sunday": "Unavailable"
            }
        },
        {
            "name": "Dr. Vikram Singh",
            "specialization": "Neurologist",
            "fee": 700,
            "username": "vikram",
            "password": generate_password_hash("123456"),
            "availability": {
                "Monday": ["10:00", "13:00"],
                "Tuesday": ["15:00", "18:00"],
                "Wednesday": "Unavailable",
                "Thursday": ["09:00", "12:00"],
                "Friday": "Unavailable",
                "Saturday": ["11:00", "14:00"],
                "Sunday": "Unavailable"
            }
        },
        {
            "name": "Dr. Kavita Joshi",
            "specialization": "ENT Specialist",
            "fee": 350,
            "username": "kavita",
            "password": generate_password_hash("123456"),
            "availability": {
                "Monday": ["09:00", "12:00"],
                "Tuesday": "Unavailable",
                "Wednesday": ["14:00", "17:00"],
                "Thursday": ["09:30", "12:30"],
                "Friday": "Unavailable",
                "Saturday": ["10:00", "13:00"],
                "Sunday": "Unavailable"
            }
        },
        {
            "name": "Dr. Arjun Nair",
            "specialization": "Psychiatrist",
            "fee": 650,
            "username": "arjun",
            "password": generate_password_hash("123456"),
            "availability": {
                "Monday": "Unavailable",
                "Tuesday": ["09:00", "12:00"],
                "Wednesday": ["15:00", "18:00"],
                "Thursday": "Unavailable",
                "Friday": ["10:00", "13:00"],
                "Saturday": "Unavailable",
                "Sunday": ["11:00", "14:00"]
            }
        },
        {
            "name": "Dr. Pooja Deshmukh",
            "specialization": "Ophthalmologist",
            "fee": 500,
            "username": "pooja",
            "password": generate_password_hash("123456"),
            "availability": {
                "Monday": ["09:30", "12:30"],
                "Tuesday": "Unavailable",
                "Wednesday": ["10:00", "13:00"],
                "Thursday": ["14:00", "17:00"],
                "Friday": ["09:00", "12:00"],
                "Saturday": "Unavailable",
                "Sunday": "Unavailable"
            }
        }
    ]
    doctors_collection.insert_many(sample_doctors)



# ------------------ Custom Filter ------------------ #
@app.template_filter("datetime")
def format_time(value, fmt="%I:%M %p"):
    try:
        return datetime.strptime(value, "%H:%M").strftime(fmt)
    except Exception:
        return value

# ------------------ Patient Routes ------------------ #
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/doctors")
def show_doctors():
    doctors_list = list(doctors_collection.find())
    return render_template("doctors.html", doctors=doctors_list)

@app.route("/doctor/<doctor_id>")
def doctor_details(doctor_id):
    try:
        doctor = doctors_collection.find_one({"_id": ObjectId(doctor_id)})
    except:
        doctor = None

    if not doctor:
        flash("Doctor not found!", "danger")
        return redirect(url_for("show_doctors"))

    return render_template("doctor_details.html", doctor=doctor)

# ------------------ Book Appointment ------------------ #
@app.route("/book/<doctor_id>", methods=["GET", "POST"])
def book_appointment(doctor_id):
    if "user" not in session:
        flash("Please login to book an appointment", "warning")
        return redirect(url_for("login"))

    try:
        doctor = doctors_collection.find_one({"_id": ObjectId(doctor_id)})
    except:
        doctor = None

    if not doctor:
        flash("Doctor not found!", "danger")
        return redirect(url_for("show_doctors"))

    # Doctor fee
    fee = doctor.get("fee", 0)

    if request.method == "POST":
        patient_name = session["user"]
        patient_email = request.form.get("patient_email")
        date = request.form.get("date")
        time = request.form.get("time")   # user enters time

        if not (patient_name and patient_email and date and time):
            flash("All fields are required!", "danger")
            return redirect(url_for("book_appointment", doctor_id=doctor_id))

        appointments_collection.insert_one({
            "doctor_id": str(doctor["_id"]),
            "doctor_name": doctor["name"],
            "doctor_specialization": doctor["specialization"],
            "patient_name": patient_name,
            "patient_email": patient_email,
            "date": date,
            "time": time,
            "fee": fee
        })

        flash(f"Appointment Confirmed with {doctor['name']} at {time}!", "success")
        return redirect(url_for("my_appointments"))

    return render_template("book_appointment.html", doctor=doctor, fee=fee)

# ------------------ My Appointments ------------------ #
@app.route("/appointments")
def my_appointments():
    if "user" not in session:
        flash("Please login to view your appointments", "warning")
        return redirect(url_for("login"))

    appointments = list(appointments_collection.find({"patient_name": session["user"]}))
    return render_template("appointments.html", appointments=appointments)

# ------------------ Patient Auth ------------------ #
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return redirect(url_for("register"))

        if users_collection.find_one({"email": email}):
            flash("Email already exists! Please use another email.", "warning")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)
        users_collection.insert_one({
            "username": username,
            "email": email,
            "password": hashed_password
        })

        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username_or_email = request.form.get("username")
        password = request.form.get("password")

        user = users_collection.find_one({
            "$or": [{"email": username_or_email}, {"username": username_or_email}]
        })

        if not user:
            flash("User not found! Please register first.", "danger")
            return redirect(url_for("login"))

        if not check_password_hash(user["password"], password):
            flash("Invalid password! Please try again.", "danger")
            return redirect(url_for("login"))

        session["user"] = user["username"]
        flash(f"Welcome, {user['username']}!", "success")
        return redirect(url_for("show_doctors"))

    return render_template("login.html")
@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Logged out successfully!", "success")
    return redirect(url_for("home"))

# ------------------ Doctor Auth ------------------ #
@app.route("/doctor/login", methods=["GET", "POST"])
def doctor_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        doctor = doctors_collection.find_one({"username": username})

        if doctor and check_password_hash(doctor["password"], password):
            session["doctor"] = str(doctor["_id"])
            flash(f"Welcome Dr. {doctor['name']}!", "success")
            return redirect(url_for("doctor_dashboard"))
        else:
            flash("Invalid credentials!", "danger")
            return redirect(url_for("doctor_login"))

    return render_template("doctor_login.html")

@app.route("/doctor/dashboard")
def doctor_dashboard():
    if "doctor" not in session:
        flash("Please login to view dashboard", "warning")
        return redirect(url_for("doctor_login"))

    doctor_id = session["doctor"]
    doctor = doctors_collection.find_one({"_id": ObjectId(doctor_id)})
    appointments = list(appointments_collection.find({"doctor_id": doctor_id}))

    return render_template("doctor_dashboard.html", doctor=doctor, appointments=appointments)

@app.route("/doctor/logout")
def doctor_logout():
    session.pop("doctor", None)
    flash("Logged out successfully!", "success")
    return redirect(url_for("doctor_login"))

if __name__ == "__main__":
    app.run(debug=True)
