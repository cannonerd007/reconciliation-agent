from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Reconciliation Agent API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # LLM Settings
    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    
    # Threshold defaults
    FUZZY_THRESHOLD: float = 0.85
    LLM_TRIGGER_THRESHOLD: float = 0.50

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
