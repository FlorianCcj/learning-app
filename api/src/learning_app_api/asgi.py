"""Entry point for uvicorn, `fastapi dev` and Vercel."""

from learning_app_api.config import Settings
from learning_app_api.main import create_app

app = create_app(Settings())
