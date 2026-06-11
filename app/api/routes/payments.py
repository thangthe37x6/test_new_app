import stripe
from fastapi import APIRouter, HTTPException

from app.core.config import STRIPE_SECRET_KEY
from app.schemas.payment import PaymentIntentRequest

stripe.api_key = STRIPE_SECRET_KEY

router = APIRouter(tags=["payments"])


@router.post("/create-payment-intent")
def create_payment_intent(data: PaymentIntentRequest):
    try:
        if data.amount <= 0:
            raise HTTPException(status_code=400, detail="Amount must be greater than 0")

        payment_intent = stripe.PaymentIntent.create(
            amount=data.amount,
            currency="cad",
            automatic_payment_methods={
                "enabled": True,
            },
        )

        return {
            "id": payment_intent.id,
            "clientSecret": payment_intent.client_secret,
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
