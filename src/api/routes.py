from fastapi import APIRouter
from src.api.controllers import servers


router = APIRouter()
router.include_router(servers.router)