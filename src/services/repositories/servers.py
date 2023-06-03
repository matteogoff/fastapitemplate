from odmantic import Model, ObjectId, AIOEngine
from odmantic.query import QueryExpression

from typing import Union, List, Optional, Any

from src.services.models.server_models import VirtualServerRecord, PhysicalServerRecord


class ServerRepository():

    engine = AIOEngine(database="fastapi-template")

    async def QueryServers(self, query:dict[str, Any]) -> List[Union[VirtualServerRecord, PhysicalServerRecord]]:
        result: List[Union[VirtualServerRecord, PhysicalServerRecord]] = []

        await self.engine.find(Union[VirtualServerRecord, PhysicalServerRecord], query)



        return result
    
    def build_query(self, data: Optional[dict[str, Any]]) -> QueryExpression:
        query =  QueryExpression()  # Create an empty query expression
        
        if data is not None:
            for key, value in data.items():
                query. &= Q(**{f"data__{key}": value})
    
        return query