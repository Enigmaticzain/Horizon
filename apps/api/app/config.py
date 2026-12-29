from pydantic_settings import BaseSettings
class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./horizon.db"
    SECRET_KEY: str = "dev-only-change-me-0123456789abcdef0123456789abcdef"
    STORAGE_DIR: str = "./storage"
    MAX_UPLOAD_MB: int = 100
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"
    model_config = {"env_file": ".env", "extra": "ignore"}
settings = Settings()
