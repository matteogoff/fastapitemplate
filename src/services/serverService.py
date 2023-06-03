from fastapi import Depends
from typing import Optional, List, Union
from src.services.repositories.servers import ServerRepository
from src.services.models.server_models import VirtualServerRecord, PhysicalServerRecord 

class QueryServers():
    repository:ServerRepository = Depends(ServerRepository)


    async def Query(self, query:Optional[dict]) -> List[Union[VirtualServerRecord, PhysicalServerRecord]]:
        results:List[Union[VirtualServerRecord, PhysicalServerRecord]] = []
        
        results = await self.repository.QueryServers(query=query)

        return results
