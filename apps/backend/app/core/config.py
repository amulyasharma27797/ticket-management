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
    embedding_model: str = ""
    chroma_host: str = ""
    chroma_port: int = 8000
    rag_collection_name: str = "support_kb"
    rag_internal_collection_name: str = "chaser_internal_docs"
    internal_docs_path: str = ""
    rag_top_k: int = 4
    # Chroma cosine distance: lower = more similar; chunks above this are treated as non-RAG turns.
    rag_max_distance: float = 0.48
    assistant_memory_summarize_over: int = 12
    assistant_memory_keep_recent: int = 6

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def llm_configured(self) -> bool:
        return bool(self.llm_api_key.strip())

    @property
    def embedding_model_name(self) -> str:
        explicit = self.embedding_model.strip()
        if explicit:
            return explicit
        provider = self.llm_provider.strip().lower()
        if provider == "openai":
            return "text-embedding-3-small"
        return "gemini-embedding-001"

    @property
    def chroma_configured(self) -> bool:
        return bool(self.chroma_host.strip())

    @property
    def chroma_url(self) -> str:
        if not self.chroma_configured:
            return ""
        return f"http://{self.chroma_host.strip()}:{self.chroma_port}"


settings = Settings()
