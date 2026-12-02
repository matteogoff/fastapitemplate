from typing import Optional

from pydantic import BaseModel


class BaseVacRecord(BaseModel):
    id: str
    type: str


class Asset(BaseVacRecord):
    fgid: str
    cost_accountable_fgid: Optional[str] = None
