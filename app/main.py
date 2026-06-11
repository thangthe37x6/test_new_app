from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes import auth, foods, orders, payments, users, web
from app.core.config import UPLOADS_DIR
from app.db.init_db import init_db


def create_app() -> FastAPI:
    app = FastAPI()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")
    app.include_router(auth.router)
    app.include_router(users.router)
    app.include_router(foods.router)
    app.include_router(payments.router)
    app.include_router(orders.router)
    app.include_router(web.router)
    app.on_event("startup")(init_db)

    return app


app = create_app()
