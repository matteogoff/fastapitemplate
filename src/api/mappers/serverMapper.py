import logging
from typing import Iterable, List, Optional, Union

from pydantic import ValidationError

from src.api.models.server_models import PhysicalServer, VirtualServer
from src.services.models.server_models import PHYSICAL_SERVER, VIRTUAL_SERVER, ServerRecord

logger = logging.getLogger(__name__)

Server = Union[PhysicalServer, VirtualServer]

# API field names that are stored under a different name in MongoDB.
_STORAGE_FIELDS = {"id": "_id"}


class ServerMapper:

    def map_list_to_response(self, records: Iterable[ServerRecord]) -> List[Server]:
        mapped = (self.map_to_response(record) for record in records)
        return [server for server in mapped if server is not None]

    def map_to_response(self, record: ServerRecord) -> Optional[Server]:
        """Convert a stored record to its API model, or None (logged) if it can't be."""
        common = dict(
            id=str(record.id),
            fgid=record.fgid,
            cost_accountable_fgid=record.cost_accountable_fgid,
            fqdn=record.fqdn,
        )
        try:
            if record.type == VIRTUAL_SERVER:
                return VirtualServer(
                    **common,
                    vCPUs=record.vCPUs,
                    build_date=record.build_date,
                    pci=record.pci,
                )
            if record.type == PHYSICAL_SERVER:
                return PhysicalServer(**common, hardware=record.hardware)
        except ValidationError as exc:
            logger.warning("Skipping invalid %s record %s: %s", record.type, record.id, exc)
            return None

        logger.warning("Skipping record %s with unknown type %r", record.id, record.type)
        return None

    @staticmethod
    def storage_field(api_field: str) -> str:
        """Translate an API field name to the MongoDB field name."""
        return _STORAGE_FIELDS.get(api_field, api_field)
