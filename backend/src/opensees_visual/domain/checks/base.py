"""Contrato de las verificaciones de diseño (semáforo ok / warn / fail)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum

from opensees_visual.domain.model import SoilProfile
from opensees_visual.domain.postprocessing import FootingResponse, MemberResponse

WARNING_RATIO = 0.8


class CheckStatus(StrEnum):
    OK = "ok"
    WARN = "warn"
    FAIL = "fail"
    NOT_APPLICABLE = "na"


@dataclass(frozen=True, slots=True)
class CheckResult:
    key: str
    label: str
    value: float
    limit: float | None
    unit: str
    status: CheckStatus
    detail: str = ""


@dataclass(frozen=True)
class CheckContext:
    drifts: list[float]
    drift_limit: float | None
    members: list[MemberResponse]
    footings: list[FootingResponse]
    soil: SoilProfile


def status_for(value: float, limit: float | None) -> CheckStatus:
    if limit is None:
        return CheckStatus.NOT_APPLICABLE
    if value > limit:
        return CheckStatus.FAIL
    return CheckStatus.WARN if value > WARNING_RATIO * limit else CheckStatus.OK


class Check(ABC):
    @abstractmethod
    def evaluate(self, ctx: CheckContext) -> CheckResult: ...
