import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from app.core.config import Settings
from app.db.database import Base
from app.main import create_app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    settings = Settings(
        app_name="Test API", environment="testing", database_url="sqlite://",
        api_key="test-key-for-automated-tests-123456",
    )
    with TestClient(create_app(settings, engine=engine)) as client:
        yield client
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def auth_headers():
    return {"X-API-Key": "test-key-for-automated-tests-123456"}
