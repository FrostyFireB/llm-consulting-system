from app.infra.celery_app import celery_app
from app.services.openrouter_client import ask_openrouter


@celery_app.task(name="llm_request")
def llm_request(
    prompt: str,
    system: str | None = None,
    temperature: float = 0.7,
) -> str:
    messages: list[dict[str, str]] = []

    if system:
        messages.append({"role": "system", "content": system})

    messages.append({"role": "user", "content": prompt})

    return ask_openrouter(
        messages=messages,
        temperature=temperature,
    )