from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    OPENAI_API_KEY: str = Field(default="")
    MODEL_NAME: str = Field(default="gpt-4o-mini")
    EMBEDDING_MODEL: str = Field(default="sentence-transformers/all-MiniLM-L6-v2")
    DB_URL: str = Field(default="sqlite:///./atoz.db")
    INDEX_PATH: str = Field(default="./data/faiss_index")
    DATA_DIR: str = Field(default="./data")
    MAX_HISTORY: int = Field(default=8)
    COMPANY_NAME: str = Field(default="AtoZ Shopify")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
