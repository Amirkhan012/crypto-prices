from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "crypto-prices"
    env: str = "local"
    log_level: str = "INFO"
    database_url: str = (
        "postgresql+psycopg://crypto_prices:crypto_prices@"
        "localhost:5432/crypto_prices")
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()
