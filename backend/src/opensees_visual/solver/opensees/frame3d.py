"""Pórtico espacial en OpenSees: 6 grados de libertad por nudo, losas como rigidDiaphragm."""

import math
from types import ModuleType

from opensees_visual.domain.loads.lateral3d import Direction, LateralCase3D, no_lateral
from opensees_visual.domain.model import ElementKind3D, Frame3D
from opensees_visual.domain.results import Modal3DResult, Mode3D, Static3DResult, TimeHistory3DResult
from opensees_visual.domain.soil.springs3d import FoundationSprings3D
from opensees_visual.errors import SolverError
from opensees_visual.solver.ports import TimeHistoryRequest

SOIL_TAG_OFFSET = 10_000
PATTERN_TAG = 1
# Transformaciones: vecxz elegido para que el eje local y sea X en columnas y Z (vertical) en vigas.
# Así Iz (fuerte, b·h³/12) trabaja con h en X para columnas y con h vertical para vigas.
TRANSF = {
    ElementKind3D.COLUMN: (1, (0, 1, 0)),
    ElementKind3D.BEAM_X: (2, (0, -1, 0)),
    ElementKind3D.BEAM_Y: (3, (1, 0, 0)),
}
SPRING_MATS = range(201, 207)
MOTION_SERIES_TAG, MOTION_PATTERN_TAG = 2, 2
G = 9.81


class Frame3DWriter:
    def __init__(self, ops: ModuleType) -> None:
        self.ops = ops

    def write(self, frame: Frame3D, springs: FoundationSprings3D | None) -> dict[int, int]:
        """Define el modelo. Devuelve {nodo de base: nodo donde leer la reacción}."""
        ops = self.ops
        ops.model("basic", "-ndm", 3, "-ndf", 6)
        for n in frame.nodes:
            ops.node(n.id, n.x, n.y, n.z)
        supports = self._supports(frame, springs)
        for tag, vecxz in TRANSF.values():
            ops.geomTransf("Linear", tag, *vecxz)
        E, G = frame.material.elastic_modulus_kpa, frame.material.shear_modulus_kpa
        for e in frame.elements:
            s = e.section
            ops.element(
                "elasticBeamColumn",
                e.id,
                e.node_i,
                e.node_j,
                s.area,
                E,
                G,
                s.torsion_constant,
                s.inertia_weak,
                s.inertia,
                TRANSF[e.kind][0],
            )
        for d in frame.diaphragms:
            ops.node(d.node_id, d.x, d.y, d.z)
            ops.fix(d.node_id, 0, 0, 1, 1, 1, 0)
            slaves = [
                frame.node_at(ix, iy, d.level).id for iy in range(frame.bays_y + 1) for ix in range(frame.bays_x + 1)
            ]
            ops.rigidDiaphragm(3, d.node_id, *slaves)
            ops.mass(d.node_id, d.mass, d.mass, 0.0, 0.0, 0.0, d.rotational_inertia)
        return supports

    def _supports(self, frame: Frame3D, springs: FoundationSprings3D | None) -> dict[int, int]:
        ops, supports = self.ops, {}
        if springs is None:
            for n in frame.base_nodes:
                ops.fix(n.id, 1, 1, 1, 1, 1, 1)
                supports[n.id] = n.id
            return supports
        k = (
            springs.horizontal,
            springs.horizontal,
            springs.vertical,
            springs.rocking_x,
            springs.rocking_y,
            springs.torsion,
        )
        for tag, stiffness in zip(SPRING_MATS, k, strict=True):
            ops.uniaxialMaterial("Elastic", tag, stiffness)
        for n in frame.base_nodes:
            ground = SOIL_TAG_OFFSET + n.id
            ops.node(ground, n.x, n.y, n.z)
            ops.fix(ground, 1, 1, 1, 1, 1, 1)
            ops.element("zeroLength", ground, ground, n.id, "-mat", *SPRING_MATS, "-dir", 1, 2, 3, 4, 5, 6)
            supports[n.id] = ground
        return supports

    def loads(self, frame: Frame3D, lateral: LateralCase3D) -> None:
        ops = self.ops
        ops.timeSeries("Linear", PATTERN_TAG)
        ops.pattern("Plain", PATTERN_TAG, PATTERN_TAG)
        cx, cy = frame.center
        for f in lateral.forces:
            d = frame.diaphragms[f.level - 1]
            # una fuerza en el centro geométrico equivale a la misma fuerza en el maestro más un momento torsor
            ex, ey = (0.0, 0.0) if lateral.at_mass_center else (cx - d.x, cy - d.y)
            if lateral.direction == "x":
                ey += lateral.accidental
            else:
                ex += lateral.accidental
            if lateral.direction == "x":
                ops.load(d.node_id, f.force, 0.0, 0.0, 0.0, 0.0, -ey * f.force)
            else:
                ops.load(d.node_id, 0.0, f.force, 0.0, 0.0, 0.0, ex * f.force)
        for e in frame.elements:
            if e.distributed_load:
                ops.eleLoad("-ele", e.id, "-type", "-beamUniform", -e.distributed_load, 0.0)

    def configure(self) -> None:
        ops = self.ops
        ops.system("UmfPack")
        ops.numberer("RCM")
        ops.constraints("Transformation")


def run_static(
    ops: ModuleType, frame: Frame3D, springs: FoundationSprings3D | None, lateral: LateralCase3D
) -> Static3DResult:
    writer = Frame3DWriter(ops)
    supports = writer.write(frame, springs)
    writer.loads(frame, lateral)
    writer.configure()
    ops.integrator("LoadControl", 1.0)
    ops.algorithm("Linear")
    ops.analysis("Static")
    if ops.analyze(1) != 0:
        raise SolverError("El análisis estático 3D no convergió")
    ops.reactions()
    return Static3DResult(
        displacements={n.id: tuple(ops.nodeDisp(n.id)) for n in frame.nodes},
        element_forces={e.id: tuple(ops.eleResponse(e.id, "localForce")) for e in frame.elements},
        support_reactions={base: tuple(ops.nodeReaction(r)) for base, r in supports.items()},
        diaphragm_displacements={d.level: tuple(ops.nodeDisp(d.node_id)) for d in frame.diaphragms},
    )


def run_modal(ops: ModuleType, frame: Frame3D, springs: FoundationSprings3D | None, n_modes: int) -> Modal3DResult:
    writer = Frame3DWriter(ops)
    writer.write(frame, springs)
    writer.configure()
    n = max(1, min(n_modes, 3 * frame.stories))  # cada losa aporta 3 GDL con masa
    eigenvalues = _eigen(ops, n)
    if not eigenvalues or any(v <= 0 or math.isinf(v) for v in eigenvalues):
        raise SolverError("El análisis modal 3D no produjo valores propios válidos")
    total_mass = sum(d.mass for d in frame.diaphragms)
    total_inertia = sum(d.rotational_inertia for d in frame.diaphragms)
    modes = []
    for k, lam in enumerate(eigenvalues, start=1):
        phi = {d.node_id: ops.nodeEigenvector(d.node_id, k) for d in frame.diaphragms}
        generalized = sum(
            d.mass * (phi[d.node_id][0] ** 2 + phi[d.node_id][1] ** 2) + d.rotational_inertia * phi[d.node_id][5] ** 2
            for d in frame.diaphragms
        )
        lx = sum(d.mass * phi[d.node_id][0] for d in frame.diaphragms)
        ly = sum(d.mass * phi[d.node_id][1] for d in frame.diaphragms)
        lr = sum(d.rotational_inertia * phi[d.node_id][5] for d in frame.diaphragms)
        modes.append(
            Mode3D(
                number=k,
                omega=math.sqrt(lam),
                shape={n.id: tuple(ops.nodeEigenvector(n.id, k)) for n in frame.nodes},
                participation=(
                    lx**2 / generalized / total_mass,
                    ly**2 / generalized / total_mass,
                    lr**2 / generalized / total_inertia,
                ),
            )
        )
    return Modal3DResult(tuple(modes))


def _eigen(ops: ModuleType, n: int) -> list[float]:
    """Arpack es rápido pero falla si n se acerca al número de GDL con masa (edificios bajos):
    entonces se usa Lapack, que resuelve el problema completo (lento, pero el modelo es pequeño)."""
    try:
        values = ops.eigen("-genBandArpack", n)
        if values and all(0 < v < math.inf for v in values):
            return values
    except Exception:  # noqa: BLE001 - el binding lanza un OpenSeesError genérico
        pass
    try:
        return ops.eigen("-fullGenLapack", n)
    except Exception as exc:  # pragma: no cover
        raise SolverError("El análisis modal 3D falló") from exc


def run_time_history(
    ops: ModuleType,
    frame: Frame3D,
    springs: FoundationSprings3D | None,
    req: TimeHistoryRequest,
    omegas: tuple[float, float],
    direction: Direction,
) -> TimeHistory3DResult:
    """Gravedad constante + aceleración uniforme en la base en X o en Y (Newmark, Rayleigh en modos 1 y 2)."""
    writer = Frame3DWriter(ops)
    supports = writer.write(frame, springs)
    writer.loads(frame, no_lateral(direction))
    writer.configure()
    ops.integrator("LoadControl", 1.0)
    ops.algorithm("Linear")
    ops.analysis("Static")
    if ops.analyze(1) != 0:
        raise SolverError("Falló la aplicación de la gravedad")
    ops.loadConst("-time", 0.0)
    ops.wipeAnalysis()

    w1, w2 = omegas
    ops.rayleigh(req.damping_ratio * 2 * w1 * w2 / (w1 + w2), 0.0, 0.0, req.damping_ratio * 2 / (w1 + w2))
    m = req.motion
    steps = min(len(m.accelerations), int(round(req.duration / m.dt)))
    ops.timeSeries(
        "Path", MOTION_SERIES_TAG, "-dt", m.dt, "-values", *m.accelerations[:steps], "-factor", G * req.scale
    )
    dof = 1 if direction == "x" else 2
    ops.pattern("UniformExcitation", MOTION_PATTERN_TAG, dof, "-accel", MOTION_SERIES_TAG)
    writer.configure()
    ops.integrator("Newmark", 0.5, 0.25)
    ops.algorithm("Linear", "-factorOnce")  # lineal: la matriz efectiva no cambia, se factoriza una vez
    ops.analysis("Transient")

    every = max(1, round(1 / (req.frames_per_second * m.dt)))
    pga = max(abs(a) for a in m.accelerations[:steps]) * req.scale
    out = TimeHistory3DResult(tuple(d.level for d in frame.diaphragms), [], [], [], [], pga)
    for k in range(steps):
        if ops.analyze(1, m.dt) != 0:
            raise SolverError(f"El análisis dinámico 3D falló en t = {k * m.dt:.2f} s")
        if k % every:
            continue
        ops.reactions("-dynamic")
        out.times.append(round(ops.getTime(), 4))
        out.floors.append(
            [
                (round(u[0], 7), round(u[1], 7), round(u[5], 9))
                for u in (ops.nodeDisp(d.node_id) for d in frame.diaphragms)
            ]
        )
        out.base_shear.append(-sum(ops.nodeReaction(r, dof) for r in supports.values()))
        out.ground_acceleration.append(m.accelerations[k] * req.scale)
    return out
