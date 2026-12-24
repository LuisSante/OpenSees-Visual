"""Espectro de respuesta de un registro y escalamiento al espectro de la norma (E.030, art. 30.1)."""

import math
from collections.abc import Callable, Sequence

G = 9.81


def spectral_acceleration(accelerations_g: Sequence[float], dt: float, period: float, damping: float = 0.05) -> float:
    """Pseudoaceleración máxima Sa [g] de un oscilador lineal (Newmark de aceleración promedio)."""
    w = 2 * math.pi / period
    c, k = 2 * damping * w, w * w  # masa unitaria
    k_eff = k + 2 * c / dt + 4 / dt**2
    u = v = 0.0
    a = -accelerations_g[0] * G
    peak = 0.0
    for ag in accelerations_g[1:]:
        p = -ag * G
        rhs = p + (4 / dt**2 + 2 * c / dt) * u + (4 / dt + c) * v + a
        u_new = rhs / k_eff
        v_new = 2 * (u_new - u) / dt - v
        a = 4 * (u_new - u) / dt**2 - 4 * v / dt - a
        u, v = u_new, v_new
        peak = max(peak, abs(u))
    return w * w * peak / G


def scale_to_spectrum(
    accelerations_g: Sequence[float],
    dt: float,
    T: float,
    target: Callable[[float], float],
    samples: int = 14,
) -> float:
    """Factor para que el espectro del registro no quede por debajo del objetivo entre 0.2T y 1.5T.

    E.030 (art. 30.1.2) pide escalar cada registro para que, en ese rango, su espectro no sea menor
    que el espectro de diseño con R = 1.
    """
    periods = [0.2 * T * (7.5 ** (i / (samples - 1))) for i in range(samples)]  # 0.2T … 1.5T, espaciado log
    return max(target(t) / spectral_acceleration(accelerations_g, dt, t) for t in periods)
