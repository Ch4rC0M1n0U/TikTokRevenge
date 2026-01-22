"""
Configuration de l'application
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Paramètres de l'application"""
    
    # Base de données
    POSTGRES_USER: str = "tiktok_osint"
    POSTGRES_PASSWORD: str = "secure_password_2026"
    POSTGRES_DB: str = "tiktok_osint"
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    
    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    # Application
    DEBUG: bool = True
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    
    # Ports (non-standards)
    BACKEND_PORT: int = 8765
    FRONTEND_PORT: int = 3456
    
    # Tailscale
    TAILSCALE_IP: str = "100.64.0.2"
    
    # Stockage
    RECORDINGS_PATH: str = "/app/data/recordings"
    EXPORTS_PATH: str = "/app/data/exports"
    
    # Redis (pour Celery)
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    
    @property
    def REDIS_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"
    
    # TikTok
    MAX_CONCURRENT_MONITORS: int = 10
    RECORDING_CHUNK_DURATION: int = 300  # 5 minutes
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
