from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database тохиргоо
    DB_HOST: str = "localhost"
    DB_PORT: int = 3307
    DB_USER: str = "root"
    DB_PASSWORD: str = "Test#123"
    DB_NAME: str = "eco2"
    
    # JWT тохиргоо
    JWT_SECRET_KEY: str = "eco2-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # API тохиргоо
    API_PORT: int = 8000
    API_HOST: str = "0.0.0.0"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
