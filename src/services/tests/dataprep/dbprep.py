from odmantic import AIOEngine

from typing import Union, List, Optional, Any

from src.services.models.server_models import VirtualServerRecord, PhysicalServerRecord

async def create_db_records():

    engine = AIOEngine(database="fastapi-template")

    list = [VirtualServerRecord(type='VirtualServer',fqdn='fastapitest01.sbux.test',vCPUs=4,fgid='00006'),
        VirtualServerRecord(type='VirtualServer',fqdn='fastapitest02.sbux.test',vCPUs=4,fgid='00006')]

    await engine.save_all(list)