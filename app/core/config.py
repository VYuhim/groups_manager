from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "FastAPI Best Practices"
    debug: bool = False
    secret_key: str = Field("change_me", env="SECRET_KEY")
    access_token_expire_minutes: int = Field(15, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    algorithm: str = Field("HS256", env="ALGORITHM")
    database_url: str = Field("sqlite:///./test.db", env="DATABASE_URL")

    class Config:
        env_file = ".env"


settings = Settings()

