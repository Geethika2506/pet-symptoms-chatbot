from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Auth (validates incoming JWTs from mobile app)
    jwt_secret: str = ""
    jwt_algorithm: str = "HS256"

    # Database
    database_url: str = ""

    # OpenAI
    openai_api_key: str = ""

    # Environment
    environment: str = "development"
    log_level: str = "INFO"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
