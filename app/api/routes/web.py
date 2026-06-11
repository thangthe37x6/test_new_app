from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from app.web.pages import get_web_app_html

router = APIRouter(tags=["web"])


@router.get("/", response_class=HTMLResponse)
def web_home():
    return HTMLResponse(content=get_web_app_html())


@router.get("/web", response_class=HTMLResponse)
def web_app():
    return HTMLResponse(content=get_web_app_html())


@router.get("/history", response_class=HTMLResponse)
def history_page():
    return HTMLResponse(content=get_web_app_html())


@router.get("/cart", response_class=HTMLResponse)
def cart_page():
    return HTMLResponse(content=get_web_app_html())


@router.get("/checkout", response_class=HTMLResponse)
def checkout_page():
    return HTMLResponse(content=get_web_app_html())
