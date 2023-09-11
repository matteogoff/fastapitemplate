from __future__ import annotations
import uvicorn

from fastapi import FastAPI
from src.api.routes import router as api_router
from typing import List, Optional, Union

app = FastAPI(
    title='Template API',
    description='Python 3.11 Template API',
    version='1.0.0',
    # Currently this turns everything into a 404
    # servers=[{'url': '/template/api/v1'}],
)

app.include_router(api_router)

if __name__ == '__main__':
    uvicorn.run("main:app", host='127.0.0.1', port=8005, log_level="info", reload=True)
    print("running")