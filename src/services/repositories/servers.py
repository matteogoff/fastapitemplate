from typing import Any, Dict, List, Optional, Sequence, Tuple

from odmantic import AIOEngine
from odmantic.query import SortExpression
from pymongo.errors import OperationFailure

from src.services.models.server_models import ServerRecord

# (MongoDB field name, 1 for ascending / -1 for descending)
SortSpec = Sequence[Tuple[str, int]]


class InvalidQueryError(ValueError):
    """MongoDB rejected the query (for example, a malformed $regex)."""


class ServerRepository:
    def __init__(self, engine: AIOEngine):
        self.engine = engine

    async def query_servers(
        self,
        query: Optional[Dict[str, Any]] = None,
        sort: Optional[SortSpec] = None,
        skip: int = 0,
        limit: Optional[int] = None,
    ) -> List[ServerRecord]:
        # Always finish with _id so that paging through results is deterministic.
        sort_fields = dict(sort or ())
        sort_fields.setdefault("_id", 1)

        try:
            return await self.engine.find(
                ServerRecord,
                query or {},
                sort=SortExpression(sort_fields),
                skip=skip,
                limit=limit,
            )
        except OperationFailure as exc:
            message = (exc.details or {}).get("errmsg") or str(exc)
            raise InvalidQueryError(message) from exc
