from fastapi import Depends
from odmantic import AIOEngine

from src.api.factories.database import get_engine
from src.api.mappers.serverMapper import ServerMapper
from src.services.repositories.servers import ServerRepository


def get_server_repository(engine: AIOEngine = Depends(get_engine)) -> ServerRepository:
    return ServerRepository(engine)


def get_server_mapper() -> ServerMapper:
    return ServerMapper()
