from typing import Iterable, List

from odmantic import AIOEngine

from src.services.models.server_models import PHYSICAL_SERVER, VIRTUAL_SERVER, ServerRecord


def virtual(fqdn: str, vCPUs: int = 4, fgid: str = "00006", **extra) -> ServerRecord:
    return ServerRecord(type=VIRTUAL_SERVER, fqdn=fqdn, vCPUs=vCPUs, fgid=fgid, **extra)


def physical(fqdn: str, hardware: str = "Generic 2U", fgid: str = "00006", **extra) -> ServerRecord:
    return ServerRecord(type=PHYSICAL_SERVER, fqdn=fqdn, hardware=hardware, fgid=fgid, **extra)


async def insert(engine: AIOEngine, records: Iterable[ServerRecord]) -> List[ServerRecord]:
    """Insert records directly into the collection.

    mongomock doesn't support sessions, which `engine.save` uses, so tests
    write ODMantic's document representation themselves.
    """
    records = list(records)
    await engine.get_collection(ServerRecord).insert_many([record.model_dump_doc() for record in records])
    return records
