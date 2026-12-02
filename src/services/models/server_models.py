from typing import Optional

from odmantic import Model
from odmantic.config import ODMConfigDict

PHYSICAL_SERVER = "PhysicalServer"
VIRTUAL_SERVER = "VirtualServer"


class ServerRecord(Model):
    """A server asset as stored in MongoDB.

    Physical and virtual servers share one collection and are told apart by
    `type`. ODMantic does not support model inheritance, so type-specific
    fields are optional here and enforced by the API models in the mapper.
    """

    type: str
    fgid: str
    cost_accountable_fgid: Optional[str] = None
    fqdn: str

    # PhysicalServer
    hardware: Optional[str] = None

    # VirtualServer
    vCPUs: Optional[int] = None
    build_date: Optional[str] = None
    pci: Optional[bool] = None

    model_config = ODMConfigDict(collection="servers")
