from fastapi import APIRouter
from src.api.controllers import servers, compositions


router = APIRouter()
router.include_router(servers.router)
router.include_router(compositions.router)