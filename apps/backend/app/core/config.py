from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg2://ticket_user:change_me@postgres:5432/ticket_db"
    cors_origins: str = "http://localhost:5173"
    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    seed_users: bool = False
    seed_user_password: str = "change_me"

    # C2 assistant (AI Phase 0+)
    knowledge_base_path: str = ""
    llm_provider: str = "gemini"
    llm_model: str = "gemini-flash-lite-latest"
    llm_api_key: str = ""
    chroma_host: str = ""
    chroma_port: int = 8000

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def llm_configured(self) -> bool:
        return bool(self.llm_api_key.strip())

    @property
    def chroma_configured(self) -> bool:
        return bool(self.chroma_host.strip())

    @property
    def chroma_url(self) -> str:
        if not self.chroma_configured:
            return ""
        return f"http://{self.chroma_host.strip()}:{self.chroma_port}"


settings = Settings()
