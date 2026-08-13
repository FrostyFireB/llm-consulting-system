from uuid import uuid4

from celery.result import AsyncResult
from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse
from redis.asyncio import Redis
from starlette.responses import HTMLResponse

from app.core.jwt import WebTokenError, WebTokenExpiredError, decode_token
from app.infra.celery_app import celery_app
from app.infra.redis import get_redis, token_key
from app.tasks.llm_tasks import llm_request

router = APIRouter()


def get_client_id(request: Request) -> str:
    client_id = request.cookies.get("client_id")
    if client_id:
        return client_id
    return str(uuid4())


async def read_token(redis: Redis, client_id: str) -> str | None:
    return await redis.get(token_key(client_id))


async def render_home(
    request: Request,
    *,
    message: str | None = None,
    error: str | None = None,
    task_id: str | None = None,
) -> HTMLResponse:
    redis = get_redis()
    client_id = get_client_id(request)

    token = await read_token(redis, client_id)
    has_token = token is not None

    result = None
    task_status = None

    if task_id:
        async_result = AsyncResult(task_id, app=celery_app)
        task_status = async_result.status

        if async_result.ready():
            if async_result.successful():
                result = str(async_result.result)
            else:
                error = str(async_result.result)

    response = request.app.state.templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "message": message,
            "error": error,
            "has_token": has_token,
            "task_id": task_id,
            "task_status": task_status,
            "result": result,
        },
    )

    response.set_cookie(
        key="client_id",
        value=client_id,
        httponly=True,
        samesite="lax",
    )

    await redis.aclose()

    return response


@router.get("/", response_class=HTMLResponse)
async def home(
    request: Request,
    task_id: str | None = None,
) -> HTMLResponse:
    message_code = request.query_params.get("message")
    error_code = request.query_params.get("error")

    messages = {
        "token_saved": "Токен сохранён. Теперь можно отправлять запросы к модели.",
        "request_accepted": "Запрос принят и поставлен в очередь. Страница обновится автоматически.",
    }

    errors = {
        "missing_token": "Сначала сохраните JWT-токен.",
        "invalid_token": "Токен неверный. Получите новый JWT в Auth Service.",
        "token_expired": "Срок действия токена истёк. Получите новый JWT в Auth Service.",
    }

    return await render_home(
        request,
        message=messages.get(message_code),
        error=errors.get(error_code),
        task_id=task_id,
    )

@router.post("/token")
async def save_token(
    request: Request,
    token: str = Form(...),
) -> RedirectResponse:
    redis = get_redis()
    client_id = get_client_id(request)

    try:
        decode_token(token)
    except WebTokenExpiredError:
        await redis.aclose()
        return RedirectResponse(
            "/?error=token_expired",
            status_code=303,
        )
    except WebTokenError:
        await redis.aclose()
        return RedirectResponse(
            "/?error=invalid_token",
            status_code=303,
        )

    await redis.set(token_key(client_id), token, ex=3600)
    await redis.aclose()

    response = RedirectResponse(
        "/?message=token_saved",
        status_code=303,
    )
    response.set_cookie(
        key="client_id",
        value=client_id,
        httponly=True,
        samesite="lax",
    )
    return response


@router.post("/ask")
async def ask(
    request: Request,
    prompt: str = Form(...),
) -> RedirectResponse:
    redis = get_redis()
    client_id = get_client_id(request)
    token = await read_token(redis, client_id)

    if token is None:
        await redis.aclose()
        return RedirectResponse(
            "/?error=missing_token",
            status_code=303,
        )

    try:
        decode_token(token)
    except WebTokenExpiredError:
        await redis.delete(token_key(client_id))
        await redis.aclose()
        return RedirectResponse(
            "/?error=token_expired",
            status_code=303,
        )
    except WebTokenError:
        await redis.delete(token_key(client_id))
        await redis.aclose()
        return RedirectResponse(
            "/?error=invalid_token",
            status_code=303,
        )

    task = llm_request.delay(prompt)

    await redis.aclose()

    return RedirectResponse(
        f"/?message=request_accepted&task_id={task.id}",
        status_code=303,
    )


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "web-service"}