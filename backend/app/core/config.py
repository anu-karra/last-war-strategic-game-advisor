from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = ""
    github_token: str = ""
    jwt_secret: str = "dev-secret-key"
    screenshot_retention_hours: int = 24
    upload_dir: str = "uploads"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def effective_database_url(self) -> str:
        if not self.database_url or "USER:PASSWORD@HOST" in self.database_url:
            return "sqlite:///./local_demo.db"
        return self.database_url

    @property
    def is_postgres(self) -> bool:
        return self.effective_database_url.startswith("postgresql")

settings = Settings()
