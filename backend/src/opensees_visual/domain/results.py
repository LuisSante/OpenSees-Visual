"""Resultados crudos del motor de análisis (neutros respecto del motor)."""

from dataclasses import dataclass

Vector3 = tuple[float, float, float]
LocalForces = tuple[float, float, float, float, float, float]  # Ni, Vi, Mi, Nj, Vj, Mj


@dataclass(frozen=True)
class StaticResult:
    displacements: dict[int, Vector3]
    element_forces: dict[int, LocalForces]
    support_reactions: dict[int, Vector3]  # por nodo de base: (Fx, Fy, Mz) que el apoyo ejerce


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
    frames: list[list[Vector3]]  # frames[k][i] = desplazamiento del nodo node_ids[i] en times[k]
    roof_displacement: list[float]  # [m]
    base_shear: list[float]  # [kN]
    ground_acceleration: list[float]  # [g]
    pga: float = 0.0  # [g] del registro escalado, en todo el tramo analizado


Vector6 = tuple[float, float, float, float, float, float]  # ux, uy, uz, rx, ry, rz


@dataclass(frozen=True)
class Static3DResult:
    displacements: dict[int, Vector6]
    element_forces: dict[int, tuple[float, ...]]  # 12 fuerzas locales: N Vy Vz T My Mz en i y en j
    support_reactions: dict[int, Vector6]  # por nodo de base: lo que el apoyo ejerce sobre la estructura
    diaphragm_displacements: dict[int, Vector6]  # por nivel, en el centro de masa


@dataclass(frozen=True)
class Mode3D:
    number: int
    omega: float
    shape: dict[int, Vector6]  # nudos estructurales
    participation: tuple[float, float, float]  # razón de masa efectiva en X, Y y giro Z

    @property
    def period(self) -> float:
        return 2 * 3.141592653589793 / self.omega


@dataclass(frozen=True)
class Modal3DResult:
    modes: tuple[Mode3D, ...]


@dataclass(frozen=True)
class TimeHistory3DResult:
    """Movimiento de cada losa (ux, uy, rz en su centro de masa): con diafragma rígido basta para
    reconstruir el desplazamiento horizontal de todos sus nudos."""

    levels: tuple[int, ...]
    times: list[float]
    floors: list[list[tuple[float, float, float]]]  # floors[k][i] = (ux, uy, rz) del nivel levels[i]
    base_shear: list[float]  # [kN] en la dirección del sismo
    ground_acceleration: list[float]  # [g]
    pga: float
