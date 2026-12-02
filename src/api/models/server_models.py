from typing import Annotated, Literal, Optional, Union

from pydantic import Field

from src.api.models.base_model import Asset


class Server(Asset):
    fqdn: str


class PhysicalServer(Server):
    type: Literal["PhysicalServer"] = "PhysicalServer"
    hardware: str


class VirtualServer(Server):
    type: Literal["VirtualServer"] = "VirtualServer"
    vCPUs: int
    build_date: Optional[str] = None
    pci: Optional[bool] = None


# Either kind of server, chosen by its `type` field (OpenAPI: oneOf + discriminator).
ServerResponse = Annotated[Union[PhysicalServer, VirtualServer], Field(discriminator="type")]
