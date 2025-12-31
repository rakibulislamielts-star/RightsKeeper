import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "RightsKeeper - Copyright Protection SaaS"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    YOUTUBE_API_KEY: str = os.getenv("YOUTUBE_API_KEY")
    USE_MOCK_DATA: bool = os.getenv("USE_MOCK_DATA", "False").lower() == "true"
    
    STRIPE_API_KEY: str = os.getenv("STRIPE_API_KEY")
    STRIPE_WEBHOOK_SECRET: str = os.getenv("STRIPE_WEBHOOK_SECRET")
    DOMAIN_NAME: str = os.getenv("DOMAIN_NAME", "http://localhost:8000")

    SECRET_KEY: str = os.getenv("SECRET_KEY", "super-secret-key-change-me")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

settings = Settings()
