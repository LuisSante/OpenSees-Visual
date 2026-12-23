"""Historia en el tiempo: gravedad constante + aceleración uniforme en la base."""
from types import ModuleType

from opensees_visual.domain.model import FoundationSprings, Frame2D
from opensees_visual.domain.results import TimeHistoryResult
from opensees_visual.errors import SolverError
from opensees_visual.solver.ports import TimeHistoryRequest

from .model_writer import ModelWriter

GRAVITY_TAG, MOTION_SERIES_TAG, MOTION_PATTERN_TAG = 1, 2, 2
G = 9.81


def run_time_history(ops: ModuleType, frame: Frame2D, springs: FoundationSprings | None,
                     req: TimeHistoryRequest, omegas: tuple[float, float]) -> TimeHistoryResult:
    writer = ModelWriter(ops)
    supports = writer.write(frame, springs)

    # 1) Gravedad (sin cargas laterales estáticas), luego queda constante
    writer.gravity_pattern(frame, GRAVITY_TAG)
    writer.static_analysis()
    if ops.analyze(1) != 0:
        raise SolverError("Falló la aplicación de la gravedad")
    ops.loadConst("-time", 0.0)
    ops.wipeAnalysis()

    # 2) Rayleigh con ξ en los modos 1 y 2
    w1, w2 = omegas
    ops.rayleigh(req.damping_ratio * 2 * w1 * w2 / (w1 + w2), 0.0, 0.0, req.damping_ratio * 2 / (w1 + w2))

    # 3) Excitación sísmica
    m = req.motion
    steps = min(len(m.accelerations), int(round(req.duration / m.dt)))
    ops.timeSeries("Path", MOTION_SERIES_TAG, "-dt", m.dt, "-values", *m.accelerations[:steps],
                   "-factor", G * req.scale)
    ops.pattern("UniformExcitation", MOTION_PATTERN_TAG, 1, "-accel", MOTION_SERIES_TAG)
    ops.system("BandGeneral")
    ops.numberer("RCM")
    ops.constraints("Plain")
    ops.integrator("Newmark", 0.5, 0.25)
    ops.algorithm("Linear")
    ops.analysis("Transient")

    node_ids, roof = frame.structural_node_ids, frame.roof_node.id
    every = max(1, round(1 / (req.frames_per_second * m.dt)))
    pga = max(abs(a) for a in m.accelerations[:steps]) * req.scale
    out = TimeHistoryResult(node_ids, [], [], [], [], [], pga)
    for k in range(steps):
        if ops.analyze(1, m.dt) != 0:
            raise SolverError(f"El análisis dinámico falló en t = {k * m.dt:.2f} s")
        if k % every:
            continue
        ops.reactions("-dynamic")
        out.times.append(round(ops.getTime(), 4))
        out.frames.append([tuple(round(c, 7) for c in ops.nodeDisp(n)) for n in node_ids])
        out.roof_displacement.append(ops.nodeDisp(roof, 1))
        out.base_shear.append(-sum(ops.nodeReaction(r, 1) for r in supports.values()))
        out.ground_acceleration.append(m.accelerations[k] * req.scale)
    return out
