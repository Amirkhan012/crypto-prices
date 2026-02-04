from fastapi import FastAPI

from app.api.prices import router as prices_router
from app.core.config import settings


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name)

    @app.get("/check")
    def check() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(prices_router)
    return app


app = create_app()
