"""Puerto del motor de análisis: el resto de la aplicación solo conoce esta interfaz."""

from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass

from opensees_visual.domain.loads import StoryForce
from opensees_visual.domain.loads.lateral3d import Direction, LateralCase3D
from opensees_visual.domain.model import FoundationSprings, Frame2D, Frame3D
from opensees_visual.domain.results import (
    Modal3DResult,
    ModalResult,
    Static3DResult,
    StaticResult,
    TimeHistory3DResult,
    TimeHistoryResult,
)
from opensees_visual.domain.soil.springs3d import FoundationSprings3D
from opensees_visual.records import GroundMotion


@dataclass(frozen=True)
class TimeHistoryRequest:
    motion: GroundMotion
    scale: float  # factor sobre el registro
    duration: float  # [s] a analizar
    damping_ratio: float  # ξ de Rayleigh en los modos 1 y 2
    frames_per_second: int = 25  # muestreo de la salida para animación


class StructuralSolver(ABC):
    """Cada método construye el modelo desde cero: las llamadas son independientes entre sí."""

    @abstractmethod
    def run_static(
        self, frame: Frame2D, springs: FoundationSprings | None, lateral: Sequence[StoryForce]
    ) -> StaticResult:
        """Gravedad + fuerzas laterales, análisis lineal."""

    @abstractmethod
    def run_modal(self, frame: Frame2D, springs: FoundationSprings | None, n_modes: int) -> ModalResult:
        """Valores y vectores propios (masas en nudos de piso)."""

    @abstractmethod
    def run_time_history(
        self,
        frame: Frame2D,
        springs: FoundationSprings | None,
        request: TimeHistoryRequest,
        omegas: tuple[float, float],
    ) -> TimeHistoryResult:
        """Gravedad constante + aceleración en la base; omegas de los modos 1 y 2 para Rayleigh."""


class Frame3DSolver(ABC):
    """Puerto del análisis espacial. Cada llamada construye el modelo desde cero."""

    @abstractmethod
    def run_static_3d(
        self, frame: Frame3D, springs: FoundationSprings3D | None, lateral: LateralCase3D
    ) -> Static3DResult:
        """Gravedad de losas + fuerzas laterales por piso, análisis lineal."""

    @abstractmethod
    def run_modal_3d(self, frame: Frame3D, springs: FoundationSprings3D | None, n_modes: int) -> Modal3DResult:
        """Modos con masas traslacionales y rotacional en el centro de masa de cada losa."""

    @abstractmethod
    def run_time_history_3d(
        self,
        frame: Frame3D,
        springs: FoundationSprings3D | None,
        request: TimeHistoryRequest,
        omegas: tuple[float, float],
        direction: Direction,
    ) -> TimeHistory3DResult:
        """Gravedad constante + registro sísmico aplicado en la base en una dirección de planta."""
