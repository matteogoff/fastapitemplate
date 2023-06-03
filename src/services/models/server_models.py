from __future__ import annotations

from typing import Optional

from odmantic import Field, ObjectId

from src.services.models.base_model import *

class ServerRecord(AssetRecord, BaseVacRecord):
    fqdn: str


class PhysicalServerRecord(ServerRecord, AssetRecord, BaseVacRecord):
    hardware: str


class VirtualServerRecord(ServerRecord, AssetRecord, BaseVacRecord):
    vCPUs: int
    build_date: Optional[str] = None
    pci: Optional[bool] = None
