"""Seed the configured MongoDB database with sample servers.

Run from the repository root:  python -m src.utils.dataprep.dbprep
"""
import asyncio

from motor.motor_asyncio import AsyncIOMotorClient
from odmantic import AIOEngine

from src.config import get_settings
from src.services.models.server_models import PHYSICAL_SERVER, VIRTUAL_SERVER, ServerRecord

SAMPLE_SERVERS = [
    ServerRecord(type=VIRTUAL_SERVER, fqdn='fastapitest01.sbux.test', vCPUs=4, fgid='00006'),
    ServerRecord(type=VIRTUAL_SERVER, fqdn='fastapitest02.sbux.test', vCPUs=4, fgid='00006'),
    ServerRecord(type=PHYSICAL_SERVER, fqdn='fastapitest03.sbux.test', hardware='Generic 2U', fgid='00006'),
]


async def create_db_records() -> None:
    settings = get_settings()
    client = AsyncIOMotorClient(settings.mongodb_uri)
    try:
        engine = AIOEngine(client=client, database=settings.mongodb_database)
        await engine.save_all(SAMPLE_SERVERS)
    finally:
        client.close()


if __name__ == '__main__':
    print("running data population")
    asyncio.run(create_db_records())
    print("completed data population")
