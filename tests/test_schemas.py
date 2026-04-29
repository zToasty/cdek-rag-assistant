import pytest
from pydantic import ValidationError

from app.schemas import ChatRequest


def test_chat_request_trims_message() -> None:
    request = ChatRequest(session_id="session-1", message="  Привет  ")
    assert request.message == "Привет"


def test_chat_request_rejects_blank_message() -> None:
    with pytest.raises(ValidationError):
        ChatRequest(session_id="session-1", message="   ")


def test_chat_request_rejects_invalid_session_id() -> None:
    with pytest.raises(ValidationError):
        ChatRequest(session_id="bad session", message="Привет")
