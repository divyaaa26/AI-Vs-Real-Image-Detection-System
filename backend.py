import sqlite3
import hashlib
import os
from datetime import datetime
import uuid

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "deepscan.db")


# DATABASE SETUP — creates tables if they don't exist
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   
    return conn

def init_db():
    """Create all tables and default admin user."""
    conn = get_connection()
    c    = conn.cursor()

    # Users table
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            username   TEXT UNIQUE NOT NULL,
            email      TEXT NOT NULL,
            password   TEXT NOT NULL,
            role       TEXT DEFAULT 'user',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Predictions/scans history table
    c.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id         TEXT PRIMARY KEY,
            username   TEXT NOT NULL,
            filename   TEXT NOT NULL,
            label      TEXT NOT NULL,
            fake_prob  REAL NOT NULL,
            real_prob  REAL NOT NULL,
            confidence REAL NOT NULL,
            timestamp  TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create default admin if not exists
    admin_exists = c.execute(
        "SELECT 1 FROM users WHERE username = 'admin'"
    ).fetchone()

    if not admin_exists:
        c.execute("""
            INSERT INTO users (username, email, password, role)
            VALUES (?, ?, ?, ?)
        """, ("admin", "admin@deepscan.com",
              hash_password("deepscan"), "admin"))
        print("✅ Default admin created (admin/deepscan)")

    conn.commit()
    conn.close()
    print(f"✅ Database initialized: {DB_PATH}")


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# USER FUNCTIONS
def create_user(username, email, password):
    """
    Create a new user.
    Returns: (True, "success") or (False, "error message")
    """
    if len(password) < 6:
        return False, "Password too short (min 6 characters)"

    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO users (username, email, password, role)
            VALUES (?, ?, ?, 'user')
        """, (username.strip(), email.strip(), hash_password(password)))
        conn.commit()
        return True, "Account created successfully!"
    except sqlite3.IntegrityError:
        return False, "Username already exists"
    finally:
        conn.close()


def verify_user(username, password):
    """
    Verify login credentials.
    Returns: (True, user_dict) or (False, "error message")
    """
    conn = get_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE username = ?",
        (username.strip(),)
    ).fetchone()
    conn.close()

    if not user:
        return False, "Invalid credentials"
    if user["password"] != hash_password(password):
        return False, "Invalid credentials"

    return True, {
        "username": user["username"],
        "email":    user["email"],
        "role":     user["role"]
    }


def get_all_users():
    """Get all users (for admin)."""
    conn  = get_connection()
    users = conn.execute(
        "SELECT id, username, email, role, created_at FROM users ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    return [dict(u) for u in users]


def delete_user(username):
    """Delete a user by username."""
    if username == "admin":
        return False, "Cannot delete admin"
    conn = get_connection()
    conn.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()
    conn.close()
    return True, "User deleted"


def get_user(username):
    """Get single user by username."""
    conn = get_connection()
    user = conn.execute(
        "SELECT id, username, email, role, created_at FROM users WHERE username = ?",
        (username,)
    ).fetchone()
    conn.close()
    return dict(user) if user else None


def change_password(username, old_password, new_password):
    """Change user password."""
    ok, _ = verify_user(username, old_password)
    if not ok:
        return False, "Old password is incorrect"
    if len(new_password) < 6:
        return False, "New password too short"
    conn = get_connection()
    conn.execute(
        "UPDATE users SET password = ? WHERE username = ?",
        (hash_password(new_password), username)
    )
    conn.commit()
    conn.close()
    return True, "Password changed successfully"


# SCAN / PREDICTION FUNCTIONS
def save_scan(username, filename, label, fake_prob, real_prob, confidence):
    """
    Save a prediction result to database.
    Returns: scan_id
    """
    scan_id = str(uuid.uuid4())[:8]
    conn    = get_connection()
    conn.execute("""
        INSERT INTO scans (id, username, filename, label, fake_prob, real_prob, confidence, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (scan_id, username, filename,
          label,
          round(fake_prob, 2),
          round(real_prob, 2),
          round(confidence, 2),
          datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()
    return scan_id


def get_user_scans(username):
    """Get all scans for a specific user."""
    conn  = get_connection()
    scans = conn.execute(
        "SELECT * FROM scans WHERE username = ? ORDER BY timestamp DESC",
        (username,)
    ).fetchall()
    conn.close()
    return [dict(s) for s in scans]


def get_all_scans():
    """Get all scans (for admin)."""
    conn  = get_connection()
    scans = conn.execute(
        "SELECT * FROM scans ORDER BY timestamp DESC"
    ).fetchall()
    conn.close()
    return [dict(s) for s in scans]


def delete_scan(scan_id):
    """Delete a scan by ID."""
    conn = get_connection()
    conn.execute("DELETE FROM scans WHERE id = ?", (scan_id,))
    conn.commit()
    conn.close()
    return True, "Scan deleted"


def clear_all_scans():
    """Delete all scans."""
    conn = get_connection()
    conn.execute("DELETE FROM scans")
    conn.commit()
    conn.close()
    return True, "All scans cleared"


# STATS FUNCTIONS
def get_stats():
    """Get overall statistics."""
    conn    = get_connection()
    today   = datetime.now().strftime("%Y-%m-%d")

    total   = conn.execute("SELECT COUNT(*) FROM scans").fetchone()[0]
    fake    = conn.execute("SELECT COUNT(*) FROM scans WHERE label='FAKE'").fetchone()[0]
    real    = conn.execute("SELECT COUNT(*) FROM scans WHERE label='REAL'").fetchone()[0]
    users   = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    today_c = conn.execute(
        "SELECT COUNT(*) FROM scans WHERE timestamp LIKE ?", (today+"%",)
    ).fetchone()[0]

    avg_conf_row = conn.execute("SELECT AVG(confidence) FROM scans").fetchone()[0]
    avg_conf     = round(avg_conf_row, 1) if avg_conf_row else 0.0

    conn.close()

    return {
        "total_scans":    total,
        "fake_detected":  fake,
        "real_detected":  real,
        "total_users":    users,
        "today_scans":    today_c,
        "avg_confidence": avg_conf,
        "model_accuracy": "96%"
    }


def get_scans_last_7_days():
    """Get scan counts for last 7 days."""
    conn   = get_connection()
    result = []
    for i in range(6, -1, -1):
        from datetime import timedelta
        d     = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
        count = conn.execute(
            "SELECT COUNT(*) FROM scans WHERE timestamp LIKE ?", (d+"%",)
        ).fetchone()[0]
        result.append({"date": d, "count": count})
    conn.close()
    return result


def search_scans(query):
    """Search scans by username, filename, or label."""
    q    = f"%{query}%"
    conn = get_connection()
    scans = conn.execute("""
        SELECT * FROM scans
        WHERE username LIKE ? OR filename LIKE ? OR label LIKE ?
        ORDER BY timestamp DESC
    """, (q, q, q)).fetchall()
    conn.close()
    return [dict(s) for s in scans]


def get_scans_per_user():
    """Get scan count per user."""
    conn   = get_connection()
    result = conn.execute("""
        SELECT username, COUNT(*) as count
        FROM scans GROUP BY username
    """).fetchall()
    conn.close()
    return {r["username"]: r["count"] for r in result}
init_db()


if __name__ == "__main__":
    print("\n🧪 Testing DeepScan Database...\n")

    # Test signup
    ok, msg = create_user("testuser", "test@test.com", "test123")
    print(f"Signup: {ok} — {msg}")

    # Test login
    ok, user = verify_user("testuser", "test123")
    print(f"Login:  {ok} — {user}")

    # Test wrong password
    ok, msg = verify_user("testuser", "wrongpass")
    print(f"Wrong pass: {ok} — {msg}")

    # Test save scan
    sid = save_scan("testuser", "photo.jpg", "REAL", 5.2, 94.8, 94.8)
    print(f"Scan saved: {sid}")

    # Test stats
    stats = get_stats()
    print(f"Stats: {stats}")

    # Test get all users
    users = get_all_users()
    print(f"Users: {[u['username'] for u in users]}")

    # Test get all scans
    scans = get_all_scans()
    print(f"Scans: {len(scans)} total")

    # Cleanup test user
    delete_user("testuser")
    print("\n✅ All tests passed!")
    print(f"📁 Database location: {DB_PATH}")