import respx
from httpx import Response

from app.core.config import settings
from app.services.openrouter_client import ask_openrouter


def test_openrouter_client_returns_message(monkeypatch):
    monkeypatch.setattr(settings, "openrouter_api_key", "test-key")
    monkeypatch.setattr(settings, "openrouter_model", "test-model")

    with respx.mock:
        route = respx.post(
            f"{settings.openrouter_base_url}/chat/completions"
        ).mock(
            return_value=Response(
                200,
                json={
                    "choices": [
                        {
                            "message": {
                                "content": "Mocked LLM answer"
                            }
                        }
                    ]
                },
            )
        )

        result = ask_openrouter(
            messages=[
                {
                    "role": "user",
                    "content": "Hello",
                }
            ]
        )

    assert route.called
    assert result == "Mocked LLM answer"


def test_openrouter_client_without_key_returns_message(monkeypatch):
    monkeypatch.setattr(settings, "openrouter_api_key", "")

    result = ask_openrouter(
        messages=[
            {
                "role": "user",
                "content": "Hello",
            }
        ]
    )

    assert "OpenRouter API key is not configured" in result