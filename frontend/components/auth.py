"""SQLite-backed authentication helpers for AgriSmart AI."""

import hashlib
import hmac
import secrets
import sqlite3
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "agrismart.db"


def _get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_auth_db() -> None:
    """Ensure the users table exists in agrismart.db."""
    with _get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def _hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    if salt is None:
        salt = secrets.token_hex(16)
    derived = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        120_000,
    )
    return derived.hex(), salt


def register_user(
    full_name: str,
    username: str,
    email: str,
    password: str,
) -> tuple[bool, str | dict]:
    """Create a new user account and return (success, user_dict_or_error)."""
    init_auth_db()

    clean_name = full_name.strip()
    clean_username = username.strip().lower()
    clean_email = email.strip().lower()

    if not clean_name or not clean_username or not clean_email or not password:
        return False, "All fields are required."
    if len(clean_username) < 3:
        return False, "Username must be at least 3 characters long."
    if "@" not in clean_email or "." not in clean_email.split("@")[-1]:
        return False, "Please enter a valid email address."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."

    password_hash, salt = _hash_password(password)

    try:
        with _get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO users (full_name, username, email, password_hash, salt)
                VALUES (?, ?, ?, ?, ?)
                """,
                (clean_name, clean_username, clean_email, password_hash, salt),
            )
            conn.commit()
            user_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        return False, "An account with that username or email already exists."

    return True, {
        "id": user_id,
        "full_name": clean_name,
        "username": clean_username,
        "email": clean_email,
    }


def reset_password(
    username: str,
    email: str,
    new_password: str,
) -> tuple[bool, str]:
    """Verify username + email and update the account password."""
    init_auth_db()

    clean_username = username.strip().lower()
    clean_email = email.strip().lower()

    if not clean_username or not clean_email or not new_password:
        return False, "Username, email, and new password are required."
    if len(new_password) < 6:
        return False, "New password must be at least 6 characters long."

    with _get_connection() as conn:
        row = conn.execute(
            """
            SELECT id FROM users
            WHERE lower(username) = ? AND lower(email) = ?
            """,
            (clean_username, clean_email),
        ).fetchone()

        if row is None:
            return False, "No account found matching that username and email."

        password_hash, salt = _hash_password(new_password)
        conn.execute(
            """
            UPDATE users
            SET password_hash = ?, salt = ?
            WHERE id = ?
            """,
            (password_hash, salt, row["id"]),
        )
        conn.commit()

    return True, "Password reset successfully. Please sign in with your new password."


def authenticate_user(identifier: str, password: str) -> tuple[bool, str | dict]:
    """Authenticate a user by username or email and password."""
    init_auth_db()

    clean_id = identifier.strip().lower()
    if not clean_id or not password:
        return False, "Please enter your username/email and password."

    with _get_connection() as conn:
        row = conn.execute(
            """
            SELECT id, full_name, username, email, password_hash, salt
            FROM users
            WHERE lower(username) = ? OR lower(email) = ?
            """,
            (clean_id, clean_id),
        ).fetchone()

    if row is None:
        return False, "Invalid username/email or password."

    candidate_hash, _ = _hash_password(password, row["salt"])
    if not hmac.compare_digest(candidate_hash, row["password_hash"]):
        return False, "Invalid username/email or password."

    return True, {
        "id": row["id"],
        "full_name": row["full_name"],
        "username": row["username"],
        "email": row["email"],
    }


def is_authenticated() -> bool:
    """Return True when a user session is active."""
    return bool(st.session_state.get("authenticated") and st.session_state.get("user"))


def login_session(user: dict) -> None:
    """Persist authenticated user details in Streamlit session state."""
    st.session_state["authenticated"] = True
    st.session_state["user"] = user


def logout_session() -> None:
    """Clear the authenticated user and session datasets from session state."""
    st.session_state["authenticated"] = False
    for key in (
        "user",
        "uploaded_datasets",
        "uploaded_crop_samples",
        "latest_recommendation",
        "latest_batch_recommendation",
    ):
        st.session_state.pop(key, None)


def get_user_profile(user_id: int) -> dict | None:
    """Fetch full account details for the given user id."""
    init_auth_db()
    with _get_connection() as conn:
        row = conn.execute(
            """
            SELECT id, full_name, username, email, created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()
    if row is None:
        return None
    return dict(row)


def update_user_profile(
    user_id: int,
    full_name: str,
    username: str,
    email: str,
    new_password: str = "",
) -> tuple[bool, str | dict]:
    """Update a user's profile details (and optionally password)."""
    init_auth_db()

    clean_name = full_name.strip()
    clean_username = username.strip().lower()
    clean_email = email.strip().lower()

    if not clean_name or not clean_username or not clean_email:
        return False, "Full name, username, and email are required."
    if len(clean_username) < 3:
        return False, "Username must be at least 3 characters long."
    if "@" not in clean_email or "." not in clean_email.split("@")[-1]:
        return False, "Please enter a valid email address."
    if new_password and len(new_password) < 6:
        return False, "New password must be at least 6 characters long."

    try:
        with _get_connection() as conn:
            if new_password:
                password_hash, salt = _hash_password(new_password)
                conn.execute(
                    """
                    UPDATE users
                    SET full_name = ?, username = ?, email = ?, password_hash = ?, salt = ?
                    WHERE id = ?
                    """,
                    (clean_name, clean_username, clean_email, password_hash, salt, user_id),
                )
            else:
                conn.execute(
                    """
                    UPDATE users
                    SET full_name = ?, username = ?, email = ?
                    WHERE id = ?
                    """,
                    (clean_name, clean_username, clean_email, user_id),
                )
            conn.commit()
    except sqlite3.IntegrityError:
        return False, "That username or email is already in use by another account."

    return True, {
        "id": user_id,
        "full_name": clean_name,
        "username": clean_username,
        "email": clean_email,
    }


def reset_password(
    username: str,
    email: str,
    new_password: str,
) -> tuple[bool, str]:
    """Verify username + email and update the account password."""
    init_auth_db()

    clean_username = username.strip().lower()
    clean_email = email.strip().lower()

    if not clean_username or not clean_email or not new_password:
        return False, "Username, email, and new password are required."
    if len(new_password) < 6:
        return False, "New password must be at least 6 characters long."

    with _get_connection() as conn:
        row = conn.execute(
            """
            SELECT id FROM users
            WHERE lower(username) = ? AND lower(email) = ?
            """,
            (clean_username, clean_email),
        ).fetchone()

        if row is None:
            return False, "No account found matching that username and email."

        password_hash, salt = _hash_password(new_password)
        conn.execute(
            """
            UPDATE users
            SET password_hash = ?, salt = ?
            WHERE id = ?
            """,
            (password_hash, salt, row["id"]),
        )
        conn.commit()

    return True, "Password reset successfully. Please sign in with your new password."


def require_auth(home_page) -> dict:
    """Redirect unauthenticated visitors back to Home and return the user dict."""
    if not is_authenticated():
        st.switch_page(home_page)
        st.stop()
    return st.session_state["user"]
