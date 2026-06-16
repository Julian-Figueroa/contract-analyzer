from dataclasses import dataclass
from dotenv import load_dotenv
import os

load_dotenv()


@dataclass
class Settings:
    openai_api_key: str
    llm_model: str
    embedding_model: str
    chroma_persist_dir: str
    chroma_collection_name: str
    twilio_account_sid: str
    twilio_auth_token: str
    twilio_whatsapp_from: str
    twilio_messaging_service_sid: str
    app_base_url: str
    skip_twilio_validation: bool = False


def _require(key: str) -> str:
    value = os.getenv(key)
    if not value:
        raise ValueError(f"Missing required environment variable: {key}")
    return value


settings = Settings(
    openai_api_key=_require("OPENAI_API_KEY"),
    llm_model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
    embedding_model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
    chroma_persist_dir=os.getenv("CHROMA_PERSIST_DIR", "./chroma_db"),
    chroma_collection_name=os.getenv("CHROMA_COLLECTION_NAME", "contract_analyzer"),
    twilio_account_sid=os.getenv("TWILIO_ACCOUNT_SID", ""),
    twilio_auth_token=os.getenv("TWILIO_AUTH_TOKEN", ""),
    twilio_whatsapp_from=os.getenv("TWILIO_WHATSAPP_FROM", ""),
    twilio_messaging_service_sid=os.getenv("TWILIO_MESSAGING_SERVICE_SID", ""),
    app_base_url=os.getenv("APP_BASE_URL", "http://localhost:8000"),
    skip_twilio_validation=os.getenv("SKIP_TWILIO_VALIDATION", "false").lower() == "true",
)
