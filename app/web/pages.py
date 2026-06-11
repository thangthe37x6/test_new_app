from pathlib import Path


def get_web_app_html() -> str:
    template_path = Path(__file__).resolve().parent / "templates" / "index.html"
    return template_path.read_text(encoding="utf-8")
