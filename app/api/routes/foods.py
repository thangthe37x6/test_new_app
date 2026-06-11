from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse

from app.admin.pages import get_admin_foods_html
from app.db.database import get_connection
from app.schemas.food import FoodRequest
from app.services.foods import food_values, normalize_food_category, public_food
from app.services.uploads import save_food_image

router = APIRouter(tags=["foods"])


@router.get("/foods")
def list_foods(category: str | None = None, include_unavailable: bool = False):
    filters = []
    params = []

    if category is not None:
        filters.append("category = %s")
        params.append(normalize_food_category(category))

    if not include_unavailable:
        filters.append("is_available = TRUE")

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT id, name, description, detail_description, price,
                    category, image, ingredients, weight, is_available,
                    created_at, updated_at
                FROM foods
                {where_clause}
                ORDER BY id DESC;
                """,
                params,
            )
            foods = cur.fetchall()

    return {"foods": [public_food(food) for food in foods]}


@router.get("/admin/foods", response_class=HTMLResponse)
def admin_foods_page():
    return HTMLResponse(content=get_admin_foods_html())


@router.post("/admin/uploads/foods")
async def upload_food_image(file: UploadFile = File(...)):
    image_path = await save_food_image(file)
    return {"image": image_path}


@router.post("/admin/foods")
def create_food(data: FoodRequest):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO foods (
                        name,
                        description,
                        detail_description,
                        price,
                        category,
                        image,
                        ingredients,
                        weight,
                        is_available
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb, %s, %s)
                    RETURNING id, name, description, detail_description, price,
                        category, image, ingredients, weight, is_available,
                        created_at, updated_at;
                    """,
                    food_values(data),
                )
                food = cur.fetchone()
            conn.commit()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"food": public_food(food)}


@router.patch("/admin/foods/{food_id}")
def update_food(food_id: int, data: FoodRequest):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE foods
                SET name = %s,
                    description = %s,
                    detail_description = %s,
                    price = %s,
                    category = %s,
                    image = %s,
                    ingredients = %s::jsonb,
                    weight = %s,
                    is_available = %s,
                    updated_at = NOW()
                WHERE id = %s
                RETURNING id, name, description, detail_description, price,
                    category, image, ingredients, weight, is_available,
                    created_at, updated_at;
                """,
                (*food_values(data), food_id),
            )
            food = cur.fetchone()
        conn.commit()

    if food is None:
        raise HTTPException(status_code=404, detail="Food not found")

    return {"food": public_food(food)}


@router.delete("/admin/foods/{food_id}")
def delete_food(food_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM foods
                WHERE id = %s
                RETURNING id;
                """,
                (food_id,),
            )
            deleted = cur.fetchone()
        conn.commit()

    if deleted is None:
        raise HTTPException(status_code=404, detail="Food not found")

    return {"message": "Food deleted"}
