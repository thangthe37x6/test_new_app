import random
from datetime import UTC, datetime, timedelta

import psycopg
from fastapi import APIRouter, HTTPException

from app.db.database import get_connection
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    SendResetCodeRequest,
)
from app.services.security import hash_password, verify_password
from app.services.users import normalize_phone, public_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register")
def register(data: RegisterRequest):
    phone = normalize_phone(data.phone)
    password_hash = hash_password(data.password)

    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO users (phone, name, password_hash)
                    VALUES (%s, %s, %s)
                    RETURNING id, phone, name;
                    """,
                    (phone, data.name, password_hash),
                )
                user = cur.fetchone()
            conn.commit()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="Phone already registered")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"user": public_user(user)}


@router.post("/login")
def login(data: LoginRequest):
    phone = normalize_phone(data.phone)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, phone, name, password_hash
                FROM users
                WHERE phone = %s;
                """,
                (phone,),
            )
            user = cur.fetchone()

    if user is None or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid phone or password")

    return {"user": public_user(user)}


@router.post("/forgot-password/send-code")
def send_reset_code(data: SendResetCodeRequest):
    phone = normalize_phone(data.phone)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE phone = %s;", (phone,))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="Phone not found")

            code = f"{random.randint(0, 999999):06d}"
            expires_at = datetime.now(UTC) + timedelta(minutes=10)
            cur.execute(
                """
                INSERT INTO password_reset_codes (phone, code, expires_at)
                VALUES (%s, %s, %s);
                """,
                (phone, code, expires_at),
            )
        conn.commit()

    return {
        "message": "Reset code created",
        "dev_code": code,
        "expires_in_minutes": 10,
    }


@router.post("/forgot-password/reset")
def reset_password(data: ResetPasswordRequest):
    phone = normalize_phone(data.phone)
    now = datetime.now(UTC)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, code
                FROM password_reset_codes
                WHERE phone = %s
                    AND used_at IS NULL
                    AND expires_at > %s
                ORDER BY id DESC
                LIMIT 1;
                """,
                (phone, now),
            )
            reset_code = cur.fetchone()

            if reset_code is None or reset_code["code"] != data.code:
                raise HTTPException(status_code=400, detail="Invalid or expired code")

            cur.execute(
                """
                UPDATE users
                SET password_hash = %s
                WHERE phone = %s
                RETURNING id;
                """,
                (hash_password(data.new_password), phone),
            )
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="Phone not found")

            cur.execute(
                """
                UPDATE password_reset_codes
                SET used_at = %s
                WHERE id = %s;
                """,
                (now, reset_code["id"]),
            )
        conn.commit()

    return {"message": "Password updated"}
