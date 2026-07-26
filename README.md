# SafeHer — Women Safety Management System
## DBMS Class Project

---

## Project Structure

```
women_safety_app/
├── schema.sql          ← Run this in MySQL Workbench FIRST
├── app.py              ← Flask backend (Python)
├── requirements.txt    ← Python dependencies
└── templates/
    └── index.html      ← Frontend (HTML/CSS/JS)
```

---

## Setup Instructions

### Step 1 — MySQL Workbench
1. Open MySQL Workbench
2. Connect to your local MySQL server
3. Open `schema.sql` and click ▶ Run
4. This creates the `women_safety_db` database with all 4 tables + sample data

### Step 2 — Update DB Password
Open `app.py` and change line:
```python
"password": "your_mysql_password",
```
to your actual MySQL root password.

### Step 3 — Install Python dependencies
```bash
pip install flask flask-cors mysql-connector-python
```

### Step 4 — Run Flask
```bash
python app.py
```
Server starts at `http://localhost:5000`

### Step 5 — Open the app
Open `templates/index.html` in your browser directly, **or** add this route to app.py and visit `http://localhost:5000`:
```python
from flask import render_template

@app.route("/")
def index():
    return render_template("index.html")
```

---

## Database Schema (ER Diagram Tables)

| Table                | Key Fields                                      | Relation        |
|---------------------|-------------------------------------------------|-----------------|
| USERS               | user_id, name, email, phone, password           | Primary table   |
| EMERGENCY_CONTACTS  | contact_id, user_id → FK, contact_name, phone   | 1 User : M Contacts |
| SOS_ALERTS          | alert_id, user_id → FK, location, status        | 1 User : M Alerts   |
| INCIDENTS           | incident_id, user_id → FK, type, location, desc | 1 User : M Incidents|

---

## DBMS Concepts Demonstrated

| Concept            | Where                                              |
|--------------------|----------------------------------------------------|
| DDL (CREATE TABLE) | schema.sql — table creation with constraints       |
| DML (INSERT)       | sample data inserts in schema.sql                  |
| Foreign Keys       | user_id FK in all 3 child tables                   |
| ON DELETE CASCADE  | deleting a user removes all their data             |
| SELECT with WHERE  | every API endpoint filters by user_id              |
| JOIN (4 tables)    | Dashboard VIEW joins all tables                    |
| GROUP BY           | user_alert_summary VIEW aggregates counts          |
| CREATE VIEW        | user_alert_summary and active_alerts_with_user     |
| ENUM type          | SOS_ALERTS.status = active/resolved/cancelled      |
| SHA2 hashing       | password stored as SHA-256 hash                    |

---

## Default Login (Sample Data)
- Email: `priya@example.com` / Password: `pass123`
- Email: `ananya@example.com` / Password: `pass456`
- Email: `riya@example.com` / Password: `pass789`
