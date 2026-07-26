from flask import Flask, request, jsonify, session, render_template
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import hashlib
import smtplib
from email.mime.text import MIMEText

# ── Email config ── Update these with your Gmail credentials
EMAIL_SENDER = ""
EMAIL_PASSWORD = ""  # Use Gmail App Password

app = Flask(__name__)
app.secret_key = "women_safety_secret_key"
CORS(app, supports_credentials=True)

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "##your pass",   # <-- change this
    "database": "##your db"
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

def sha256(text):
    return hashlib.sha256(text.encode()).hexdigest()

# ── Auth ──────────────────────────────────────────────────────────────────────

@app.route("/api/register", methods=["POST"])
def register():
    d = request.json
    try:
        conn = get_db(); cur = conn.cursor()
        cur.execute(
            "INSERT INTO USERS (name, email, phone, password) VALUES (%s,%s,%s,SHA2(%s,256))",
            (d["name"], d["email"], d["phone"], d["password"])
        )
        conn.commit()
        user_id = cur.lastrowid
        session["user_id"] = user_id
        session["name"] = d["name"]
        return jsonify({"ok": True, "user_id": user_id, "name": d["name"]})
    except Error as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    finally:
        cur.close(); conn.close()

@app.route("/api/login", methods=["POST"])
def login():
    d = request.json
    try:
        conn = get_db(); cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT user_id, name FROM USERS WHERE email=%s AND password=SHA2(%s,256)",
            (d["email"], d["password"])
        )
        user = cur.fetchone()
        if user:
            session["user_id"] = user["user_id"]
            session["name"] = user["name"]
            return jsonify({"ok": True, **user})
        return jsonify({"ok": False, "error": "Invalid credentials"}), 401
    finally:
        cur.close(); conn.close()

@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"ok": True})

@app.route("/api/me")
def me():
    if "user_id" in session:
        return jsonify({"ok": True, "user_id": session["user_id"], "name": session["name"]})
    return jsonify({"ok": False}), 401

# ── Emergency Contacts ────────────────────────────────────────────────────────

@app.route("/api/contacts")
def get_contacts():
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False}), 401
    conn = get_db(); cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM EMERGENCY_CONTACTS WHERE user_id=%s", (uid,))
    rows = cur.fetchall()
    cur.close(); conn.close()
    return jsonify({"ok": True, "data": rows})

@app.route("/api/contacts", methods=["POST"])
def add_contact():
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False, "error": "Not logged in"}), 401
    d = request.json
    try:
        conn = get_db(); cur = conn.cursor()
        cur.execute(
            "INSERT INTO EMERGENCY_CONTACTS (user_id, contact_name, contact_phone, contact_email, relationship) VALUES (%s,%s,%s,%s,%s)",
            (uid, d["contact_name"], d["contact_phone"], d.get("contact_email", ""), d["relationship"])
        )
        conn.commit()
        cid = cur.lastrowid
        return jsonify({"ok": True, "contact_id": cid})
    except Error as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    finally:
        cur.close(); conn.close()

@app.route("/api/contacts/<int:cid>", methods=["DELETE"])
def delete_contact(cid):
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False}), 401
    conn = get_db(); cur = conn.cursor()
    cur.execute("DELETE FROM EMERGENCY_CONTACTS WHERE contact_id=%s AND user_id=%s", (cid, uid))
    conn.commit()
    cur.close(); conn.close()
    return jsonify({"ok": True})

# ── SOS Alerts ────────────────────────────────────────────────────────────────

@app.route("/api/alerts")
def get_alerts():
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False}), 401
    conn = get_db(); cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM SOS_ALERTS WHERE user_id=%s ORDER BY alert_time DESC", (uid,))
    rows = cur.fetchall()
    cur.close(); conn.close()
    return jsonify({"ok": True, "data": rows})

@app.route("/api/alerts", methods=["POST"])
def send_sos():
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False}), 401
    d = request.json
    location = d.get("location", "Unknown")
    conn = get_db(); cur = conn.cursor(dictionary=True)
    cur.execute(
        "INSERT INTO SOS_ALERTS (user_id, location, status) VALUES (%s,%s,'active')",
        (uid, location)
    )
    conn.commit()
    aid = cur.lastrowid
    # Fetch user name and contacts with emails
    cur.execute("SELECT name FROM USERS WHERE user_id=%s", (uid,))
    user = cur.fetchone()
    cur.execute("SELECT contact_name, contact_email FROM EMERGENCY_CONTACTS WHERE user_id=%s AND contact_email IS NOT NULL AND contact_email != ''", (uid,))
    contacts = cur.fetchall()
    cur.close(); conn.close()
    # Send emails
    user_name = user["name"] if user else "Someone"
    maps_url = f"https://www.google.com/maps?q={location.replace(' ', '+')}"
    body = f"""🚨 SOS ALERT from {user_name}

Location: {location}
Map: {maps_url}

This is an automated emergency alert from SafeHer."""
    # Send emails via single SMTP connection
    sent = 0
    email_error = None
    if contacts:
        try:
            with smtplib.SMTP("smtp.gmail.com", 587) as s:
                s.ehlo()
                s.starttls()
                s.ehlo()
                s.login(EMAIL_SENDER, EMAIL_PASSWORD)
                for c in contacts:
                    msg = MIMEText(body)
                    msg["Subject"] = f"SOS Alert from {user_name} - SafeHer"
                    msg["From"] = EMAIL_SENDER
                    msg["To"] = c["contact_email"]
                    s.send_message(msg)
                    sent += 1
                    print(f"Email sent to {c['contact_email']}")
        except Exception as e:
            email_error = str(e)
            print("Email error:", e)
    return jsonify({"ok": True, "alert_id": aid, "emails_sent": sent, "email_error": email_error})

@app.route("/api/alerts/<int:aid>/resolve", methods=["PATCH"])
def resolve_alert(aid):
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False}), 401
    conn = get_db(); cur = conn.cursor()
    cur.execute("UPDATE SOS_ALERTS SET status='resolved' WHERE alert_id=%s AND user_id=%s", (aid, uid))
    conn.commit()
    cur.close(); conn.close()
    return jsonify({"ok": True})

# ── Incidents ─────────────────────────────────────────────────────────────────

@app.route("/api/incidents")
def get_incidents():
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False}), 401
    conn = get_db(); cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM INCIDENTS WHERE user_id=%s ORDER BY date_time DESC", (uid,))
    rows = cur.fetchall()
    cur.close(); conn.close()
    return jsonify({"ok": True, "data": rows})

@app.route("/api/incidents", methods=["POST"])
def add_incident():
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False}), 401
    d = request.json
    conn = get_db(); cur = conn.cursor()
    cur.execute(
        "INSERT INTO INCIDENTS (user_id, incident_type, description, location, date_time) VALUES (%s,%s,%s,%s,%s)",
        (uid, d["incident_type"], d.get("description",""), d["location"], d.get("date_time") or None)
    )
    conn.commit()
    iid = cur.lastrowid
    cur.close(); conn.close()
    return jsonify({"ok": True, "incident_id": iid})

@app.route("/api/incidents/<int:iid>", methods=["DELETE"])
def delete_incident(iid):
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False}), 401
    conn = get_db(); cur = conn.cursor()
    cur.execute("DELETE FROM INCIDENTS WHERE incident_id=%s AND user_id=%s", (iid, uid))
    conn.commit()
    cur.close(); conn.close()
    return jsonify({"ok": True})

# ── Dashboard summary (JOIN query) ────────────────────────────────────────────

@app.route("/api/dashboard")
def dashboard():
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False}), 401
    conn = get_db(); cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM user_alert_summary WHERE user_id=%s", (uid,))
    row = cur.fetchone()
    cur.close(); conn.close()
    return jsonify({"ok": True, "data": row})

@app.route("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True, port=5000)
