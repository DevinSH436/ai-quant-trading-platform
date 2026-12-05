import os
import psycopg2

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    return psycopg2.connect(DATABASE_URL)


# ----------------------------
# INIT DB
# ----------------------------
def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        username TEXT UNIQUE,
        password TEXT,
        api_key TEXT,
        api_secret TEXT
    )
    """)

    conn.commit()
    conn.close()


# ----------------------------
# ADD USER
# ----------------------------
def add_user(username, password, api_key, api_secret):
    conn = get_connection()
    c = conn.cursor()

    try:
        c.execute(
            "INSERT INTO users (username, password, api_key, api_secret) VALUES (%s, %s, %s, %s)",
            (username, password, api_key, api_secret)
        )
        conn.commit()
    except Exception as e:
        print("❌ Error adding user:", e)

    conn.close()


# ----------------------------
# GET USER
# ----------------------------
def get_user_by_username(username):
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT * FROM users WHERE username = %s", (username,))
    user = c.fetchone()

    conn.close()
    return user


def get_user_by_id(user_id):
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user = c.fetchone()

    conn.close()
    return user


def update_password(user_id, password_hash):
    conn = get_connection()
    c = conn.cursor()

    c.execute("UPDATE users SET password = %s WHERE id = %s", (password_hash, user_id))

    conn.commit()
    conn.close()


def get_all_users():
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT * FROM users")
    users = c.fetchall()

    conn.close()
    return users
