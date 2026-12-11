import secrets
from fastapi import Header, HTTPException, status
from app.core.config import Settings


def make_api_key_dependency(settings: Settings):
    def verify_api_key(
        x_api_key: str | None = Header(default=None, alias="X-API-Key")
    ) -> None:
        expected = settings.api_key.get_secret_value()
        if x_api_key is None or not secrets.compare_digest(x_api_key, expected):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or missing API key",
                headers={"WWW-Authenticate": "ApiKey"},
            )
    return verify_api_key
