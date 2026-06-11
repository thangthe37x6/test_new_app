from pathlib import Path


def get_admin_foods_html() -> str:
    template_path = Path(__file__).resolve().parent / "templates" / "foods.html"
    return template_path.read_text(encoding="utf-8")
