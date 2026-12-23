"""Puerto del motor de análisis: el resto de la aplicación solo conoce esta interfaz."""
from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass

from opensees_visual.domain.loads import StoryForce
from opensees_visual.domain.model import FoundationSprings, Frame2D
from opensees_visual.domain.results import ModalResult, StaticResult, TimeHistoryResult
from opensees_visual.records import GroundMotion


@dataclass(frozen=True)
class TimeHistoryRequest:
    motion: GroundMotion
    scale: float                 # factor sobre el registro
    duration: float              # [s] a analizar
    damping_ratio: float         # ξ de Rayleigh en los modos 1 y 2
    frames_per_second: int = 25  # muestreo de la salida para animación


class StructuralSolver(ABC):
    """Cada método construye el modelo desde cero: las llamadas son independientes entre sí."""

    @abstractmethod
    def run_static(self, frame: Frame2D, springs: FoundationSprings | None,
                   lateral: Sequence[StoryForce]) -> StaticResult:
        """Gravedad + fuerzas laterales, análisis lineal."""

    @abstractmethod
    def run_modal(self, frame: Frame2D, springs: FoundationSprings | None, n_modes: int) -> ModalResult:
        """Valores y vectores propios (masas en nudos de piso)."""

    @abstractmethod
    def run_time_history(self, frame: Frame2D, springs: FoundationSprings | None,
                         request: TimeHistoryRequest, omegas: tuple[float, float]) -> TimeHistoryResult:
        """Gravedad constante + aceleración en la base; omegas de los modos 1 y 2 para Rayleigh."""
