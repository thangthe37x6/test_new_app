from pydantic import BaseModel, Field


class OrderItem(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    price: int = Field(ge=0)
    quantity: int = Field(gt=0)


class CreateOrderRequest(BaseModel):
    user_id: int = Field(gt=0)
    amount: int = Field(gt=0)
    total_amount: int | None = Field(default=None, gt=0)
    payment_percent: int = Field(default=100, gt=0, le=100)
    billing_address: str = Field(min_length=5, max_length=500)
    currency: str = Field(default="cad", min_length=3, max_length=10)
    items: list[OrderItem] = Field(min_length=1)
    stripe_payment_intent_id: str | None = Field(default=None, max_length=255)


class CancelOrderRequest(BaseModel):
    user_id: int = Field(gt=0)
