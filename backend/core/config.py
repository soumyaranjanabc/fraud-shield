from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://postgres:secret@localhost:5432/fraudshield"

    # Redis
    REDIS_URL: str = "redis://localhost:6379"

    # API Keys — you'll fill these in .env
    ANTHROPIC_API_KEY: str = ""
    VIRUSTOTAL_API_KEY: str = ""
    GOOGLE_API_KEY: str = ""
    SERPAPI_KEY: str = ""

    class Config:
        env_file = "backend/.env"

settings = Settings()