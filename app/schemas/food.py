from pydantic import BaseModel, Field


class FoodRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=500)
    price: int = Field(ge=0)
    category: str = Field(default="today", min_length=1, max_length=30)
    image: str = Field(default="assets/images/test_image.jpg", max_length=500)
    detail_description: str | None = Field(default=None, max_length=1200)
    ingredients: list[str] = Field(default_factory=list)
    weight: str | None = Field(default=None, max_length=80)
    is_available: bool = True
