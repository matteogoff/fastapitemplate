from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from odmantic import AIOEngine

from src.api.errors import register_error_handlers
from src.api.routes import router as api_router
from src.config import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create one MongoDB client for the app's lifetime and close it on shutdown."""
    settings = get_settings()
    client = AsyncIOMotorClient(settings.mongodb_uri)
    app.state.engine = AIOEngine(client=client, database=settings.mongodb_database)
    try:
        yield
    finally:
        client.close()


app = FastAPI(
    title='Template API',
    description='Python 3.13 Template API',
    version='1.0.0',
    lifespan=lifespan,
    # Currently this turns everything into a 404
    # servers=[{'url': '/template/api/v1'}],
)

register_error_handlers(app)
app.include_router(api_router)

if __name__ == '__main__':
    uvicorn.run("src.main:app", host='127.0.0.1', port=8000, log_level="info", reload=True)
