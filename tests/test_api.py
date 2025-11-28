import pytest
from starlette.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from unittest.mock import patch, MagicMock

from main import app, get_db

# Create a new database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Set up the database
Base = declarative_base()
Base.metadata.create_all(bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


class TestApi:
    def test_read_root(self, client: TestClient):
        response = client.get("/")
        assert response.status_code == 200
        assert response.json() == {"message": "Hello World"}

    def test_create_chat_session(self, client: TestClient):
        response = client.post("/chats/", json={})
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "created_at" in data

    @patch("app.agent.get_ai_response")
    def test_create_message(self, mock_get_ai_response, client: TestClient):
        # Mock the AI response
        mock_response = MagicMock()
        mock_response.content = "The capital of France is Paris."
        mock_get_ai_response.return_value = mock_response

        # First, create a chat session
        response = client.post("/chats/", json={})
        assert response.status_code == 200
        chat_session = response.json()
        chat_id = chat_session["id"]

        # Then, post a message to the chat
        response = client.post(
            f"/chats/{chat_id}/messages/",
            json={"role": "user", "content": "What is the capital of France?"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["role"] == "assistant"
        assert "Paris" in data["content"]
