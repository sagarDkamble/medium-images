from pydantic_settings import (BaseSettings,
                               SettingsConfigDict)


class Settings(BaseSettings):
    """Reads settings from the .env file."""
    model_config = SettingsConfigDict(env_file=".env")

    database_url: str = "sqlite:///chai.db"
    secret_key: str
    token_minutes: int = 30
    admin_username: str = "admin"
    admin_password: str


settings = Settings()
