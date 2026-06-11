import json

from fastapi import HTTPException

from app.schemas.food import FoodRequest


def normalize_food_category(category: str) -> str:
    normalized = category.strip().lower()
    if normalized not in {"today", "ready"}:
        raise HTTPException(
            status_code=400,
            detail="Category must be 'today' or 'ready'",
        )
    return normalized


def public_food(row: dict) -> dict:
    ingredients = row["ingredients"]
    if isinstance(ingredients, str):
        try:
            ingredients = json.loads(ingredients)
        except json.JSONDecodeError:
            ingredients = []

    return {
        "id": row["id"],
        "name": row["name"],
        "description": row["description"],
        "detail_description": row["detail_description"],
        "price": row["price"],
        "category": row["category"],
        "image": row["image"],
        "ingredients": ingredients or [],
        "weight": row["weight"],
        "is_available": row["is_available"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def food_values(data: FoodRequest) -> tuple:
    ingredients = [item.strip() for item in data.ingredients if item.strip()]
    return (
        data.name.strip(),
        data.description.strip(),
        data.detail_description.strip() if data.detail_description else None,
        data.price,
        normalize_food_category(data.category),
        data.image.strip() or "assets/images/test_image.jpg",
        json.dumps(ingredients),
        data.weight.strip() if data.weight else None,
        data.is_available,
    )
