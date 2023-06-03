from __future__ import annotations

from typing import Optional

from src.api.models.base_model import *

class Error(BaseModel):
    detail: str
    status: int
    title: str
    type: str
