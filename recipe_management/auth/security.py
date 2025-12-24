from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader
from dotenv import load_dotenv
import os

load_dotenv()

API_KEY_NAME = "api-key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

def get_api_key(api_key: str = Depends(api_key_header)):
    """Validate API key from `api-key` header.

    Supports multiple comma-separated keys:
    API_KEYS=key1,key2,key3
    """
    raw = os.getenv("API_KEYS", "")
    allowed = [k.strip() for k in raw.split(",") if k.strip()]
    if not allowed or api_key not in allowed:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API Key")
    return api_key

