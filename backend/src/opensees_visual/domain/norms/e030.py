"""Norma E.030 Diseño Sismorresistente (RNE, Perú, 2018): parámetros y análisis estático equivalente.

Referencias a artículos y tablas de la E.030-2018. Se implementa lo necesario para edificios de
concreto armado de planta y elevación rectangulares: de las irregularidades en altura solo puede
presentarse la de rigidez (piso blando), y en planta la torsional.
"""

from dataclasses import dataclass
from typing import Literal

from opensees_visual.errors import DomainError

ZoneKey = Literal[1, 2, 3, 4]
ProfileKey = Literal["S0", "S1", "S2", "S3"]
UseKey = Literal["vivienda", "oficinas", "comercio", "educacion"]
SystemKey = Literal["porticos", "dual", "muros", "mdl"]

# Tabla N° 1: factor de zona Z [g]
ZONE_FACTOR: dict[int, float] = {4: 0.45, 3: 0.35, 2: 0.25, 1: 0.10}

# Tabla N° 3: factor de suelo S por zona y perfil
SOIL_FACTOR: dict[int, dict[str, float]] = {
    4: {"S0": 0.80, "S1": 1.00, "S2": 1.05, "S3": 1.10},
    3: {"S0": 0.80, "S1": 1.00, "S2": 1.15, "S3": 1.20},
    2: {"S0": 0.80, "S1": 1.00, "S2": 1.20, "S3": 1.40},
    1: {"S0": 0.80, "S1": 1.00, "S2": 1.60, "S3": 2.00},
}

# Tabla N° 4: periodos TP y TL [s]
PERIODS: dict[str, tuple[float, float]] = {"S0": (0.3, 3.0), "S1": (0.4, 2.5), "S2": (0.6, 2.0), "S3": (1.0, 1.6)}

PROFILE_LABEL: dict[str, str] = {
    "S0": "Roca dura",
    "S1": "Roca o suelos muy rígidos",
    "S2": "Suelos intermedios",
    "S3": "Suelos blandos",
}


@dataclass(frozen=True, slots=True)
class UseCategory:
    """Tabla N° 5 (categoría y U) con la sobrecarga de la E.020 (Tabla 1) y el % de carga viva del peso
    sísmico (art. 26)."""

    key: str
    label: str
    category: str
    U: float
    live_kpa: float
    live_fraction: float


USES: dict[str, UseCategory] = {
    u.key: u
    for u in (
        UseCategory("vivienda", "Vivienda", "C", 1.0, 2.0, 0.25),
        UseCategory("oficinas", "Oficinas", "C", 1.0, 2.5, 0.25),
        UseCategory("comercio", "Comercio (tiendas)", "B", 1.3, 5.0, 0.50),
        UseCategory("educacion", "Educación (aulas)", "A2", 1.5, 2.5, 0.50),
    )
}


@dataclass(frozen=True, slots=True)
class StructuralSystem:
    """Tabla N° 7: coeficiente básico de reducción R0 (concreto armado)."""

    key: str
    label: str
    R0: float
    CT: float  # art. 28.4.1: T ≈ hn / CT


SYSTEMS: dict[str, StructuralSystem] = {
    s.key: s
    for s in (
        StructuralSystem("porticos", "Pórticos", 8.0, 35.0),
        StructuralSystem("dual", "Dual", 7.0, 60.0),
        StructuralSystem("muros", "Muros estructurales", 6.0, 60.0),
        StructuralSystem("mdl", "Muros de ductilidad limitada", 4.0, 60.0),
    )
}

DRIFT_LIMIT_CONCRETE = 0.007  # Tabla N° 11 (concreto armado)
MIN_C_OVER_R = 0.11  # art. 28.2.1
ACCIDENTAL_ECCENTRICITY = 0.05  # art. 28.5: 0.05 × dimensión perpendicular a la dirección de análisis
TORSION_IRREGULAR, TORSION_EXTREME = 1.3, 1.5  # Tabla N° 9: Δmáx / Δprom
TORSION_IP = {"regular": 1.0, "irregular": 0.75, "extreme": 0.60}
SOFT_STORY_IA = {"regular": 1.0, "irregular": 0.75, "extreme": 0.50}  # Tabla N° 8: irregularidad de rigidez
STATIC_MAX_HEIGHT = 30.0  # art. 28.1.2: estático solo en estructuras regulares de hasta 30 m (zonas 2 a 4)
DYNAMIC_MIN_FRACTION = {True: 0.80, False: 0.90}  # art. 29.4: V dinámico ≥ 80 % (regular) / 90 % del estático


def amplification_factor(T: float, TP: float, TL: float) -> float:
    """Factor de amplificación sísmica C (art. 14)."""
    if T < TP:
        return 2.5
    if T < TL:
        return 2.5 * TP / T
    return 2.5 * TP * TL / T**2


def height_exponent(T: float) -> float:
    """Exponente k de la distribución en altura (art. 28.3.2)."""
    return 1.0 if T <= 0.5 else min(0.75 + 0.5 * T, 2.0)


def torsion_class(ratio: float, max_drift: float, limit: float) -> str:
    """Irregularidad torsional (Tabla N° 9): solo aplica si Δmáx supera el 50 % de la deriva permisible."""
    if max_drift <= 0.5 * limit:
        return "regular"
    if ratio > TORSION_EXTREME:
        return "extreme"
    return "irregular" if ratio > TORSION_IRREGULAR else "regular"


def soft_story_class(stiffness: list[float]) -> str:
    """Irregularidad de rigidez (Tabla N° 8). stiffness: rigidez lateral Ki = Vi/Δi de cada entrepiso, de
    abajo hacia arriba. Irregular si Ki < 0.70·Ki+1 o < 0.80 del promedio de los tres superiores;
    extrema si Ki < 0.60·Ki+1 o < 0.70 del promedio."""
    worst = "regular"
    for i in range(len(stiffness) - 1):
        k, above = stiffness[i], stiffness[i + 1 : i + 4]
        r_next = k / above[0]
        r_avg = k / (sum(above) / len(above)) if len(above) == 3 else float("inf")
        if r_next < 0.60 or r_avg < 0.70:
            return "extreme"
        if r_next < 0.70 or r_avg < 0.80:
            worst = "irregular"
    return worst


def static_allowed(zone: int, regular: bool, height: float) -> bool:
    """Art. 28.1.2: en zona 1 siempre; en las demás, solo estructuras regulares de hasta 30 m."""
    return zone == 1 or (regular and height <= STATIC_MAX_HEIGHT)


@dataclass(frozen=True, slots=True)
class SeismicParameters:
    zone: int
    profile: str
    use: UseCategory
    system: StructuralSystem

    def __post_init__(self) -> None:
        if self.zone not in ZONE_FACTOR:
            raise DomainError(f"Zona sísmica inválida: {self.zone}")
        if self.profile not in PERIODS:
            raise DomainError(f"Perfil de suelo inválido: {self.profile}")

    @property
    def Z(self) -> float:
        return ZONE_FACTOR[self.zone]

    @property
    def S(self) -> float:
        return SOIL_FACTOR[self.zone][self.profile]

    @property
    def TP(self) -> float:
        return PERIODS[self.profile][0]

    @property
    def TL(self) -> float:
        return PERIODS[self.profile][1]

    @property
    def U(self) -> float:
        return self.use.U

    def C(self, T: float) -> float:
        return amplification_factor(T, self.TP, self.TL)

    def spectral_acceleration(self, T: float, R: float = 1.0) -> float:
        """Espectro de la norma Sa/g = Z·U·C·S / R (art. 29.2); con R = 1, el espectro elástico."""
        return self.Z * self.U * self.C(T) * self.S / R


@dataclass(frozen=True, slots=True)
class SeismicDesign:
    """Resultado del análisis estático equivalente en una dirección (art. 28)."""

    params: SeismicParameters
    T: float
    R: float
    Ia: float
    Ip: float
    weight: float  # peso sísmico P [kN]
    k: float
    C: float
    coefficient: float  # Z·U·C·S / R, ya con el mínimo C/R ≥ 0.11
    base_shear: float  # V [kN]
    forces: tuple[float, ...]  # Fi por nivel [kN], de abajo hacia arriba
    regular: bool

    @property
    def inelastic_factor(self) -> float:
        """Desplazamientos laterales inelásticos = 0.75·R (regular) u 0.85·R (irregular) × elásticos (art. 31.1)."""
        return (0.75 if self.regular else 0.85) * self.R


def static_design(
    params: SeismicParameters,
    T: float,
    floor_weights: list[float],
    elevations: list[float],
    Ip: float = 1.0,
    Ia: float = 1.0,
) -> SeismicDesign:
    """V = Z·U·C·S/R · P con R = R0·Ia·Ip, y Fi = αi·V con αi = Pi·hi^k / Σ Pj·hj^k."""
    R = params.system.R0 * Ia * Ip
    C = params.C(T)
    coefficient = params.Z * params.U * max(C / R, MIN_C_OVER_R) * params.S
    P = sum(floor_weights)
    V = coefficient * P
    k = height_exponent(T)
    weights = [w * h**k for w, h in zip(floor_weights, elevations, strict=True)]
    total = sum(weights)
    forces = tuple(V * w / total if total else 0.0 for w in weights)
    return SeismicDesign(params, T, R, Ia, Ip, P, k, C, coefficient, V, forces, regular=Ip == 1.0 and Ia == 1.0)
