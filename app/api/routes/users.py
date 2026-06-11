import psycopg
from fastapi import APIRouter, HTTPException

from app.db.database import get_connection
from app.schemas.user import UpdateUserRequest
from app.services.users import normalize_phone, public_user

router = APIRouter(tags=["users"])


@router.patch("/users/{user_id}")
def update_user(user_id: int, data: UpdateUserRequest):
    phone = normalize_phone(data.phone)

    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE users
                    SET phone = %s,
                        name = %s
                    WHERE id = %s
                    RETURNING id, phone, name;
                    """,
                    (phone, data.name, user_id),
                )
                user = cur.fetchone()
            conn.commit()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="Phone already registered")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    return {"user": public_user(user)}
