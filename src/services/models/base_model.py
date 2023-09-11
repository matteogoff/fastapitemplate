from __future__ import annotations

from typing import List, Optional

from odmantic import Model, Field


class BaseVacRecord(Model):
    type: str



class AssetRecord(BaseVacRecord):
    fgid: str
    cost_accountable_fgid: Optional[str] = None


