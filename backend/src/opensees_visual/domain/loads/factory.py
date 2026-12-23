"""Proveedor nulo (sin carga lateral)."""

from opensees_visual.domain.model import Frame2D

from .base import LateralLoadProvider, StoryForce


class NoLateralLoad(LateralLoadProvider):
    key = "none"
    label = "Sin carga lateral"

    def compute(self, frame: Frame2D) -> list[StoryForce]:
        return []

    @property
    def drift_limit(self) -> None:
        return None
