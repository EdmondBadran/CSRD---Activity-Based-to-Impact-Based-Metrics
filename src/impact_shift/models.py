from dataclasses import dataclass
from enum import IntEnum


class Level(IntEnum):
    """Where a KPI sits on the results chain, from what the company did to what changed for people."""

    ACTIVITY = 1
    OUTPUT = 2
    OUTCOME = 3
    IMPACT = 4

    @property
    def label(self):
        return self.name.lower()


@dataclass(frozen=True)
class Kpi:
    id: str
    name: str
    standard: str  # "S2" or "S3"
    topic: str = ""
    description: str = ""
    level_override: Level | None = None


@dataclass(frozen=True)
class Impact:
    id: str
    name: str
    standard: str
    topic: str
    nature: str  # "actual" or "potential"
    scale: int  # 1-4, how grave for each person affected
    scope: int  # 1-4, how widespread
    irremediability: int  # 1-4, how hard it is to put right
    likelihood: int | None = None  # 1-5, only for potential impacts
    human_rights: bool = False
    people_affected: int | None = None
