def normalize_phone(phone: str) -> str:
    return phone.strip().replace(" ", "")


def public_user(row: dict) -> dict:
    return {
        "id": row["id"],
        "phone": row["phone"],
        "name": row["name"],
    }
