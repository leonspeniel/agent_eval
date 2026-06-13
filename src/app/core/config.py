import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Pydantic Settings automatically loads from environment or .env file
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # GCP & Vertex Configuration
    PROJECT_ID: str = os.environ.get("GOOGLE_CLOUD_PROJECT", "codevipassana015")
    LOCATION: str = os.environ.get("GOOGLE_CLOUD_REGION", "us-central1")
    BUCKET_URI: str = f"gs://{PROJECT_ID}-bucket"
    
    # ADK Agent Configuration
    MODEL_NAME: str = "gemini-2.5-flash"
    EXPERIMENT_NAME: str = "complaint-agent-eval"
    
    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Customer Complaint Agent Microservice"


settings = Settings()
