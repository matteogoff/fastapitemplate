from src.services.repositories.servers import ServerRepository
from src.api.mappers.serverMapper import ServerMapper

async def get_server_repository() -> ServerRepository:
    return ServerRepository()

async def get_server_mapper() -> ServerMapper:
    return ServerMapper()