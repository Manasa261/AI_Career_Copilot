"""User accounts stored in a local SQLite database."""
import hashlib, hmac, json, os, sqlite3
from contextlib import closing

DB = "career_copilot.db"
FIELDS = ("name", "email", "education", "target_role")


def _run(sql, args=()):
    with closing(sqlite3.connect(DB)) as con, con:
        con.execute("""CREATE TABLE IF NOT EXISTS users (
            email TEXT PRIMARY KEY, name TEXT, education TEXT, target_role TEXT,
            salt BLOB, password BLOB, skills TEXT DEFAULT '[]', resume TEXT DEFAULT '')""")
        cur = con.execute(sql, args)
        return cur.fetchone(), cur.rowcount


def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)


def create_user(name, email, password, education, target_role):
    salt = os.urandom(16)
    try:
        _run("INSERT INTO users (email,name,education,target_role,salt,password) VALUES (?,?,?,?,?,?)",
             (email.lower(), name, education, target_role, salt, _hash(password, salt)))
        return True
    except sqlite3.IntegrityError:
        return False


def sign_in(email, password):
    row, _ = _run("SELECT name,email,education,target_role,salt,password,skills,resume "
                  "FROM users WHERE email=?", (email.lower(),))
    if row and hmac.compare_digest(_hash(password, row[4]), row[5]):
        return {"profile": dict(zip(FIELDS, row[:4])),
                "skills": json.loads(row[6]), "resume": row[7]}
    return None


def update_profile(email, name, education, target_role):
    _run("UPDATE users SET name=?, education=?, target_role=? WHERE email=?",
         (name, education, target_role, email))


def save_resume(email, skills, resume):
    _run("UPDATE users SET skills=?, resume=? WHERE email=?",
         (json.dumps(list(skills)), resume, email))


def change_password(email, old, new):
    if not sign_in(email, old):
        return False
    salt = os.urandom(16)
    _run("UPDATE users SET salt=?, password=? WHERE email=?", (salt, _hash(new, salt), email))
    return True