"""Jerarquía de errores de la aplicación (independiente de HTTP)."""


class OpenSeesVisualError(Exception):
    """Raíz de todos los errores propios."""


class DomainError(OpenSeesVisualError):
    """Datos de entrada físicamente inválidos o inconsistentes."""


class NotFoundError(OpenSeesVisualError):
    """Recurso inexistente (p. ej. un registro sísmico)."""


class SolverError(OpenSeesVisualError):
    """El motor de análisis falló (no convergió, módulo ausente, etc.)."""
