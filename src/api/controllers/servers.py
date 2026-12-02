from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from src.api.factories import serverFactory
from src.api.mappers.serverMapper import ServerMapper
from src.api.models.error import Error
from src.api.models.server_models import PhysicalServer, ServerResponse, VirtualServer
from src.api.query import QueryParseError, parse_fields, parse_search_query, parse_sort
from src.services import InvalidQueryError, ServerRepository

MAX_LIMIT = 500

# Every field that can appear on a server in a response.
SERVER_FIELDS = frozenset(PhysicalServer.model_fields) | frozenset(VirtualServer.model_fields)

router = APIRouter(
    prefix="/servers",
    tags=["Servers"],
    responses={
        '404': {'model': Error},
    },
)


@router.get(
    '',
    response_model=List[ServerResponse],
    responses={
        '400': {'model': Error},
        '401': {'model': Error},
        '403': {'model': Error},
        'default': {'model': Error},
    },
    summary='Get Server Assets',
)
async def get_servers(
    sort_by: Optional[str] = Query(
        None,
        description="Comma-separated fields to sort by, each prefixed with `+` (ascending) or `-` (descending).",
        examples=["+fqdn,-vCPUs"],
    ),
    fields: Optional[str] = Query(
        None,
        description="Comma-separated fields to return for each server.",
        examples=["id,fqdn"],
    ),
    offset: int = Query(0, ge=0, description="Number of items to skip before returning results."),
    limit: int = Query(50, ge=1, le=MAX_LIMIT, description="Maximum number of results to return."),
    q: Optional[str] = Query(
        None,
        description="A MongoDB query, as URL-encoded JSON. See api.yaml for the supported operators.",
        examples=['{"vCPUs": {"$gte": 4}}'],
    ),
    repository: ServerRepository = Depends(serverFactory.get_server_repository),
    mapper: ServerMapper = Depends(serverFactory.get_server_mapper),
):
    """
    Get Server Assets
    """
    try:
        query = parse_search_query(q)
        sort = parse_sort(sort_by, SERVER_FIELDS)
        selected_fields = parse_fields(fields, SERVER_FIELDS)
    except QueryParseError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        records = await repository.query_servers(
            query=query,
            sort=[(mapper.storage_field(name), direction) for name, direction in sort],
            skip=offset,
            limit=limit,
        )
    except InvalidQueryError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    servers = mapper.map_list_to_response(records)

    if selected_fields is None:
        return servers

    # A partial object doesn't satisfy response_model, so return it directly.
    return JSONResponse(jsonable_encoder(
        [server.model_dump(include=selected_fields) for server in servers]
    ))
