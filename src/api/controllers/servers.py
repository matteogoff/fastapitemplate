from fastapi import APIRouter, Depends
from typing import List, Union, Optional, Dict
from src.api.models.server_models import PhysicalServer, VirtualServer
from src.api.models.error import Error
from src.api.factories import serverFactory
from src.services import ServerRepository, VirtualServerRecord, PhysicalServerRecord
from src.api.mappers.serverMapper import ServerMapper
from pydantic import BaseModel

# APIRouter creates path operations for item module
router = APIRouter(
    prefix="/servers",
    tags=["Servers"],
    responses={
        '404': {'model': Error},
    },
)

@router.post(
    '/',
    response_model=List[Union[PhysicalServer, VirtualServer]],
    responses={
        '400': {'model': Error},
        '401': {'model': Error},
        '403': {'model': Error},
        'default': {'model': Error},
    },
    tags=['Servers'],
)
async def get_servers(
    sort_by: Optional[List[str]] = None,
    fields: Optional[List[str]] = None,
    offset: Optional[int] = 0,
    limit: Optional[int] = 50,
    q: Optional[str] = None,
    service: ServerRepository = Depends(serverFactory.get_server_repository),
    mapper: ServerMapper = Depends(serverFactory.get_server_mapper)
) -> Union[List[Union[PhysicalServer, VirtualServer]], Error]:
    """
    Get Server Assets
    """
    results: List[Union[PhysicalServer, VirtualServer]] = []

    dbRes = await service.QueryServers(query={'fgid': {'$eq': '00006'}})

    results = mapper.map_list_to_response(dbRes)

    return results
