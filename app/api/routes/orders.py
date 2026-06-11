import json

from fastapi import APIRouter, HTTPException

from app.db.database import get_connection
from app.schemas.order import (
    CancelOrderRequest,
    CreateOrderRequest,
)

router = APIRouter(tags=["orders"])


@router.post("/orders")
def create_order(data: CreateOrderRequest):
    items_json = json.dumps([item.model_dump() for item in data.items])

    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id FROM users WHERE id = %s;", (data.user_id,))
                if cur.fetchone() is None:
                    raise HTTPException(status_code=404, detail="User not found")

                cur.execute(
                    """
                    INSERT INTO orders (
                        user_id,
                        amount,
                        total_amount,
                        payment_percent,
                        billing_address,
                        currency,
                        stripe_payment_intent_id,
                        items
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s::jsonb)
                    RETURNING id, user_id, amount, total_amount,
                        payment_percent, billing_address, currency, status,
                        stripe_payment_intent_id, items, created_at;
                    """,
                    (
                        data.user_id,
                        data.amount,
                        data.total_amount or data.amount,
                        data.payment_percent,
                        data.billing_address.strip(),
                        data.currency.lower(),
                        data.stripe_payment_intent_id,
                        items_json,
                    ),
                )
                order = cur.fetchone()
            conn.commit()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"order": order}


@router.get("/users/{user_id}/orders")
def get_user_orders(user_id: int, include_cancelled: bool = False):
    status_filter = "" if include_cancelled else "AND status != 'cancelled'"

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT id, user_id, amount, currency, status,
                    total_amount, payment_percent, billing_address,
                    stripe_payment_intent_id, items, created_at
                FROM orders
                WHERE user_id = %s
                    {status_filter}
                ORDER BY created_at DESC;
                """,
                (user_id,),
            )
            orders = cur.fetchall()

    return {"orders": orders}


@router.patch("/orders/{order_id}/cancel")
def cancel_order(order_id: int, data: CancelOrderRequest):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE orders
                SET status = 'cancelled'
                WHERE id = %s
                    AND user_id = %s
                    AND status != 'cancelled'
                RETURNING id, user_id, amount, currency, status,
                    total_amount, payment_percent, billing_address,
                    stripe_payment_intent_id, items, created_at;
                """,
                (order_id, data.user_id),
            )
            order = cur.fetchone()
        conn.commit()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found or already cancelled",
        )

    return {"order": order}
