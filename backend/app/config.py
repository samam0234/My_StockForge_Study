from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://stockforge:stockforge@127.0.0.1:5433/stockforge"
    jwt_secret: str = "dev-only-change-me"
    jwt_expire_minutes: int = 60 * 24
    hf_token: str = ""
    hf_model: str = "ProsusAI/finbert"
    hf_api_url: str = "https://router.huggingface.co/hf-inference/models/ProsusAI/finbert"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "gemma4:e4b"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
