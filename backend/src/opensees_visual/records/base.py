"""Registros de aceleración del suelo."""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class GroundMotion:
    key: str
    name: str
    dt: float                          # [s]
    accelerations: tuple[float, ...]   # [g]

    @property
    def duration(self) -> float:
        return self.dt * len(self.accelerations)

    @property
    def pga(self) -> float:
        return max(abs(a) for a in self.accelerations)


class GroundMotionRepository(ABC):
    @abstractmethod
    def list(self) -> list[GroundMotion]: ...

    @abstractmethod
    def get(self, key: str) -> GroundMotion: ...
