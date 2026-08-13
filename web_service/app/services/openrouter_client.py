import httpx

from app.core.config import settings


class OpenRouterError(Exception):
    pass


def ask_openrouter(
    messages: list[dict[str, str]],
    temperature: float = 0.7,
) -> str:
    if not settings.openrouter_api_key:
        return (
            "OpenRouter API key is not configured. "
            "Добавьте OPENROUTER_API_KEY в web_service/.env."
        )

    url = f"{settings.openrouter_base_url}/chat/completions"

    headers = {
        "Authorization": f"Bearer {settings.openrouter_api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": settings.openrouter_site_url,
        "X-Title": settings.openrouter_app_name,
    }

    payload = {
        "model": settings.openrouter_model,
        "messages": messages,
        "temperature": temperature,
    }

    try:
        response = httpx.post(
            url,
            headers=headers,
            json=payload,
            timeout=60,
        )
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        raise OpenRouterError(
            f"OpenRouter returned HTTP {exc.response.status_code}: {exc.response.text}"
        ) from exc
    except httpx.HTTPError as exc:
        raise OpenRouterError(f"OpenRouter request failed: {exc}") from exc

    data = response.json()

    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise OpenRouterError(f"Unexpected OpenRouter response: {data}") from exc