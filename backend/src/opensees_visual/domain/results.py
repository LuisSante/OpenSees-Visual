"""Resultados crudos del motor de análisis (neutros respecto del motor)."""
from dataclasses import dataclass

Vector3 = tuple[float, float, float]
LocalForces = tuple[float, float, float, float, float, float]   # Ni, Vi, Mi, Nj, Vj, Mj


@dataclass(frozen=True)
class StaticResult:
    displacements: dict[int, Vector3]
    element_forces: dict[int, LocalForces]
    support_reactions: dict[int, Vector3]   # por nodo de base: (Fx, Fy, Mz) que el apoyo ejerce


@dataclass(frozen=True)
class Mode:
    number: int
    omega: float
    shape: dict[int, Vector3]

    @property
    def period(self) -> float:
        return 2 * 3.141592653589793 / self.omega


@dataclass(frozen=True)
class ModalResult:
    modes: tuple[Mode, ...]


@dataclass(frozen=True)
class TimeHistoryResult:
    node_ids: tuple[int, ...]
    times: list[float]
    frames: list[list[Vector3]]       # frames[k][i] = desplazamiento del nodo node_ids[i] en times[k]
    roof_displacement: list[float]    # [m]
    base_shear: list[float]           # [kN]
    ground_acceleration: list[float]  # [g]
    pga: float = 0.0                  # [g] del registro escalado, en todo el tramo analizado
