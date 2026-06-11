import json

from app.db.database import get_connection


def init_db():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    phone VARCHAR(20) UNIQUE NOT NULL,
                    name VARCHAR(120),
                    password_hash TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS password_reset_codes (
                    id SERIAL PRIMARY KEY,
                    phone VARCHAR(20) NOT NULL,
                    code VARCHAR(6) NOT NULL,
                    expires_at TIMESTAMPTZ NOT NULL,
                    used_at TIMESTAMPTZ,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS orders (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    amount INTEGER NOT NULL,
                    total_amount INTEGER,
                    payment_percent INTEGER NOT NULL DEFAULT 100,
                    billing_address TEXT,
                    currency VARCHAR(10) NOT NULL DEFAULT 'cad',
                    status VARCHAR(30) NOT NULL DEFAULT 'paid',
                    stripe_payment_intent_id VARCHAR(255),
                    items JSONB NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
                """
            )
            cur.execute(
                """
                ALTER TABLE orders
                    ADD COLUMN IF NOT EXISTS total_amount INTEGER,
                    ADD COLUMN IF NOT EXISTS payment_percent INTEGER NOT NULL DEFAULT 100,
                    ADD COLUMN IF NOT EXISTS billing_address TEXT;
                """
            )
            cur.execute(
                """
                UPDATE orders
                SET total_amount = amount
                WHERE total_amount IS NULL;
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS foods (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(120) NOT NULL,
                    description TEXT NOT NULL,
                    detail_description TEXT,
                    price INTEGER NOT NULL CHECK (price >= 0),
                    category VARCHAR(30) NOT NULL DEFAULT 'today',
                    image TEXT NOT NULL DEFAULT 'assets/images/test_image.jpg',
                    ingredients JSONB NOT NULL DEFAULT '[]'::jsonb,
                    weight VARCHAR(80),
                    is_available BOOLEAN NOT NULL DEFAULT TRUE,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
                """
            )
            cur.execute(
                """
                ALTER TABLE foods
                    ADD COLUMN IF NOT EXISTS detail_description TEXT,
                    ADD COLUMN IF NOT EXISTS category VARCHAR(30) NOT NULL DEFAULT 'today',
                    ADD COLUMN IF NOT EXISTS image TEXT NOT NULL DEFAULT 'assets/images/test_image.jpg',
                    ADD COLUMN IF NOT EXISTS ingredients JSONB NOT NULL DEFAULT '[]'::jsonb,
                    ADD COLUMN IF NOT EXISTS weight VARCHAR(80),
                    ADD COLUMN IF NOT EXISTS is_available BOOLEAN NOT NULL DEFAULT TRUE,
                    ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW();
                """
            )
            cur.execute("SELECT COUNT(*) AS total FROM foods;")
            food_count = cur.fetchone()["total"]
            if food_count == 0:
                seed_foods = [
                    (
                        "Braised Pork",
                        "+ Canh + Com",
                        "Thit kho an kem canh va com trang.",
                        40,
                        "today",
                        "assets/images/test_image.jpg",
                        json.dumps(["Thit heo", "Trung", "Com"]),
                        "1 phan",
                    ),
                    (
                        "Fried Chicken",
                        "+ Com + Rau",
                        "Ga chien gion, com va rau an kem.",
                        55,
                        "today",
                        "assets/images/test_image.jpg",
                        json.dumps(["Ga", "Com", "Rau"]),
                        "1 phan",
                    ),
                    (
                        "Spring Rolls",
                        "+ Nuoc cham",
                        "Goi cuon dung kem nuoc cham.",
                        30,
                        "ready",
                        "assets/images/test_image.jpg",
                        json.dumps(["Banh trang", "Tom", "Rau"]),
                        "3 cuon",
                    ),
                    (
                        "Vietnamese Sausage",
                        "+ Dua leo + Rau thom",
                        "Cha lua an kem dua leo va rau thom.",
                        45,
                        "ready",
                        "assets/images/test_image.jpg",
                        json.dumps(["Cha lua", "Dua leo", "Rau thom"]),
                        "300g",
                    ),
                ]
                cur.executemany(
                    """
                    INSERT INTO foods (
                        name,
                        description,
                        detail_description,
                        price,
                        category,
                        image,
                        ingredients,
                        weight
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb, %s);
                    """,
                    seed_foods,
                )
        conn.commit()
