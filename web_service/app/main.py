from pathlib import Path

from fastapi import FastAPI
from fastapi.templating import Jinja2Templates

from app.api.routes_web import router as web_router
from app.core.config import settings

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title=settings.app_name)

app.state.templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates"),
)

app.include_router(web_router)