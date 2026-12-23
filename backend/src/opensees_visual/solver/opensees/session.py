"""OpenSees tiene un único modelo global por proceso: serializamos su uso."""
import threading
from types import ModuleType, TracebackType

_LOCK = threading.Lock()


class OpenSeesSession:
    """Context manager: bloquea el intérprete y limpia el modelo al entrar y al salir."""

    def __init__(self, ops: ModuleType) -> None:
        self.ops = ops

    def __enter__(self) -> ModuleType:
        _LOCK.acquire()
        self.ops.wipe()
        return self.ops

    def __exit__(self, exc_type: type[BaseException] | None, exc: BaseException | None,
                 tb: TracebackType | None) -> None:
        try:
            self.ops.wipe()
        finally:
            _LOCK.release()
