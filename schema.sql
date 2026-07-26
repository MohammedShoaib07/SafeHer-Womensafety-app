-- ============================================
-- Women Safety Management System
-- Schema for MySQL Workbench
-- Run this file first before starting the app
-- ============================================

CREATE DATABASE IF NOT EXISTS women_safety_db;
USE women_safety_db;

-- ============================================
-- TABLE 1: USERS
-- ============================================
CREATE TABLE IF NOT EXISTS USERS (
    user_id     INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    email       VARCHAR(150) NOT NULL UNIQUE,
    phone       VARCHAR(15)  NOT NULL,
    password    VARCHAR(255) NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- TABLE 2: EMERGENCY_CONTACTS
-- (Each user can have many contacts: 1 to M)
-- ============================================
CREATE TABLE IF NOT EXISTS EMERGENCY_CONTACTS (
    contact_id      INT AUTO_INCREMENT PRIMARY KEY,
    user_id         INT NOT NULL,
    contact_name    VARCHAR(100) NOT NULL,
    contact_phone   VARCHAR(15)  NOT NULL,
    contact_email   VARCHAR(150),
    relationship    VARCHAR(50)  NOT NULL,
    FOREIGN KEY (user_id) REFERENCES USERS(user_id) ON DELETE CASCADE
);

-- ============================================
-- TABLE 3: SOS_ALERTS
-- (Each user generates many alerts: 1 to M)
-- ============================================
CREATE TABLE IF NOT EXISTS SOS_ALERTS (
    alert_id    INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NOT NULL,
    location    VARCHAR(255) NOT NULL,
    alert_time  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status      ENUM('active', 'resolved', 'cancelled') DEFAULT 'active',
    FOREIGN KEY (user_id) REFERENCES USERS(user_id) ON DELETE CASCADE
);

-- ============================================
-- TABLE 4: INCIDENTS
-- (Each user reports many incidents: 1 to M)
-- ============================================
CREATE TABLE IF NOT EXISTS INCIDENTS (
    incident_id     INT AUTO_INCREMENT PRIMARY KEY,
    user_id         INT NOT NULL,
    incident_type   VARCHAR(100) NOT NULL,
    description     TEXT,
    location        VARCHAR(255) NOT NULL,
    date_time       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES USERS(user_id) ON DELETE CASCADE
);

-- ============================================
-- SAMPLE DATA
-- ============================================

INSERT INTO USERS (name, email, phone, password) VALUES
('Priya Sharma',   'priya@example.com',  '9876543210', SHA2('pass123', 256)),
('Ananya Mehta',   'ananya@example.com', '9123456780', SHA2('pass456', 256)),
('Riya Kapoor',    'riya@example.com',   '9001234567', SHA2('pass789', 256));

INSERT INTO EMERGENCY_CONTACTS (user_id, contact_name, contact_phone, relationship) VALUES
(1, 'Ramesh Sharma',  '9111111111', 'Father'),
(1, 'Sunita Sharma',  '9222222222', 'Mother'),
(1, 'Karan Mehta',    '9333333333', 'Brother'),
(2, 'Vijay Mehta',    '9444444444', 'Father'),
(2, 'Pooja Mehta',    '9555555555', 'Sister'),
(3, 'Arjun Kapoor',   '9666666666', 'Husband');

INSERT INTO SOS_ALERTS (user_id, location, status) VALUES
(1, 'MG Road, Bengaluru',          'resolved'),
(1, 'Koramangala, Bengaluru',      'active'),
(2, 'Indiranagar, Bengaluru',      'resolved'),
(3, 'HSR Layout, Bengaluru',       'cancelled');

INSERT INTO INCIDENTS (user_id, incident_type, description, location) VALUES
(1, 'Harassment',   'Followed by unknown person near bus stop',  'Majestic, Bengaluru'),
(1, 'Theft',        'Bag snatched near metro station',            'Cubbon Park, Bengaluru'),
(2, 'Harassment',   'Verbal abuse at workplace parking lot',      'Whitefield, Bengaluru'),
(3, 'Unsafe Area',  'Poorly lit street with no CCTV coverage',   'BTM Layout, Bengaluru');

-- ============================================
-- USEFUL VIEWS (for DBMS concepts demo)
-- ============================================

CREATE OR REPLACE VIEW user_alert_summary AS
SELECT
    u.user_id,
    u.name,
    u.email,
    COUNT(DISTINCT s.alert_id)   AS total_alerts,
    COUNT(DISTINCT e.contact_id) AS total_contacts,
    COUNT(DISTINCT i.incident_id) AS total_incidents
FROM USERS u
LEFT JOIN SOS_ALERTS s        ON u.user_id = s.user_id
LEFT JOIN EMERGENCY_CONTACTS e ON u.user_id = e.user_id
LEFT JOIN INCIDENTS i          ON u.user_id = i.user_id
GROUP BY u.user_id, u.name, u.email;

CREATE OR REPLACE VIEW active_alerts_with_user AS
SELECT
    s.alert_id,
    u.name        AS user_name,
    u.phone       AS user_phone,
    s.location,
    s.alert_time,
    s.status
FROM SOS_ALERTS s
JOIN USERS u ON s.user_id = u.user_id
WHERE s.status = 'active';
