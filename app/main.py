from fastapi import FastAPI


def create_app() -> FastAPI:
    app = FastAPI(title="Crypto Prices API")

    @app.get("/check")
    def check() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
