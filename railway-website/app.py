from flask import Flask, render_template, request, jsonify, session, redirect
import sqlite3
from datetime import datetime
from functools import wraps

app = Flask(__name__)

# Change this before putting the website online
app.secret_key = "CHANGE_THIS_TO_A_LONG_RANDOM_SECRET_KEY"

DATABASE = "database.db"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "SK@2026"


# ---------------------------------------------------------
# DATABASE
# ---------------------------------------------------------

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS enquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            mobile TEXT NOT NULL,
            from_station TEXT NOT NULL,
            to_station TEXT NOT NULL,
            journey_date TEXT NOT NULL,
            travel_class TEXT NOT NULL,
            submitted_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# ---------------------------------------------------------
# HOME
# ---------------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------------------------------------------------------
# SUBMIT ENQUIRY
# ---------------------------------------------------------

@app.route("/api/enquiry", methods=["POST"])
def submit_enquiry():

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "No data received."
        }), 400

    name = str(data.get("name", "")).strip()
    mobile = str(data.get("mobile", "")).strip()
    from_station = str(data.get("from", "")).strip()
    to_station = str(data.get("to", "")).strip()
    journey_date = str(data.get("journeyDate", "")).strip()
    travel_class = str(data.get("travelClass", "")).strip()

    # Validation
    if not name:
        return jsonify({
            "success": False,
            "message": "Name is required."
        }), 400

    if not mobile.isdigit() or len(mobile) != 10:
        return jsonify({
            "success": False,
            "message": "Enter a valid 10-digit mobile number."
        }), 400

    if not from_station or not to_station:
        return jsonify({
            "success": False,
            "message": "From and To stations are required."
        }), 400

    if from_station.lower() == to_station.lower():
        return jsonify({
            "success": False,
            "message": "From and To cannot be the same."
        }), 400

    if not journey_date:
        return jsonify({
            "success": False,
            "message": "Journey date is required."
        }), 400

    if travel_class not in ["1AC", "2AC", "3AC", "SL"]:
        return jsonify({
            "success": False,
            "message": "Please select a valid class."
        }), 400

    submitted_at = datetime.now().strftime(
        "%d-%m-%Y %I:%M:%S %p"
    )

    conn = get_db()

    conn.execute("""
        INSERT INTO enquiries
        (
            name,
            mobile,
            from_station,
            to_station,
            journey_date,
            travel_class,
            submitted_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        mobile,
        from_station,
        to_station,
        journey_date,
        travel_class,
        submitted_at
    ))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Your enquiry has been submitted successfully."
    })


# ---------------------------------------------------------
# ADMIN LOGIN PAGE
# ---------------------------------------------------------

@app.route("/admin")
def admin_page():

    if not session.get("admin_logged_in"):
        return render_template("index.html", open_admin=True)

    return render_template("index.html", open_admin=True)


# ---------------------------------------------------------
# ADMIN LOGIN API
# ---------------------------------------------------------

@app.route("/api/admin/login", methods=["POST"])
def admin_login():

    data = request.get_json()

    username = str(
        data.get("username", "")
    ).strip()

    password = str(
        data.get("password", "")
    )

    if (
        username == ADMIN_USERNAME
        and password == ADMIN_PASSWORD
    ):
        session["admin_logged_in"] = True

        return jsonify({
            "success": True
        })

    return jsonify({
        "success": False,
        "message": "Incorrect username or password."
    }), 401


# ---------------------------------------------------------
# ADMIN AUTH DECORATOR
# ---------------------------------------------------------

def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("admin_logged_in"):
            return jsonify({
                "success": False,
                "message": "Admin login required."
            }), 401

        return function(*args, **kwargs)

    return wrapper


# ---------------------------------------------------------
# GET ALL ENQUIRIES
# ---------------------------------------------------------

@app.route("/api/admin/enquiries")
@admin_required
def get_enquiries():

    conn = get_db()

    rows = conn.execute("""
        SELECT *
        FROM enquiries
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    enquiries = [dict(row) for row in rows]

    return jsonify({
        "success": True,
        "enquiries": enquiries
    })


# ---------------------------------------------------------
# DELETE ENQUIRY
# ---------------------------------------------------------

@app.route("/api/admin/enquiry/<int:enquiry_id>", methods=["DELETE"])
@admin_required
def delete_enquiry(enquiry_id):

    conn = get_db()

    cursor = conn.execute(
        "DELETE FROM enquiries WHERE id = ?",
        (enquiry_id,)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({
            "success": False,
            "message": "Enquiry not found."
        }), 404

    return jsonify({
        "success": True
    })


# ---------------------------------------------------------
# ADMIN LOGOUT
# ---------------------------------------------------------

@app.route("/api/admin/logout", methods=["POST"])
def admin_logout():

    session.clear()

    return jsonify({
        "success": True
    })


# ---------------------------------------------------------
# START
# ---------------------------------------------------------

if __name__ == "__main__":

    init_db()

    print("\n======================================")
    print(" SK Travel and Tours")
    print("======================================")
    print("Website: http://127.0.0.1:5000")
    print("Admin:   http://127.0.0.1:5000/admin")
    print("======================================\n")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )


    if __name__ == "__main__":
     init_db()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )

    