from __future__ import annotations

from typing import Optional

from pydantic import BaseModel

from src.api.models.base_model import *

class Server(Asset):
    fqdn: str


class PhysicalServer(Server):
    hardware: str


class VirtualServer(Server):
    vCPUs: int
    build_date: Optional[str] = None
    pci: Optional[bool] = None
