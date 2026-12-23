from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str
    github_token: str = ""
    github_models_base_url: str = "https://azure.com"
    chat_model: str = "gpt-4o"
    embedding_model: str = "text-embedding-3-small"
    jwt_secret: str = "dev-secret-key"
    screenshot_retention_hours: int = 24
    upload_dir: str = "uploads"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
