"""Traduce el dominio (Frame2D) a comandos de OpenSees."""
from collections.abc import Sequence
from types import ModuleType

from opensees_visual.domain.loads import StoryForce
from opensees_visual.domain.model import ElementKind, FoundationSprings, Frame2D

SOIL_TAG_OFFSET = 10_000      # nodos de terreno y resortes zeroLength
TRANSF_TAG = 1
MAT_KH, MAT_KV, MAT_KR = 101, 102, 103


class ModelWriter:
    def __init__(self, ops: ModuleType) -> None:
        self.ops = ops

    def write(self, frame: Frame2D, springs: FoundationSprings | None) -> dict[int, int]:
        """Define el modelo. Devuelve {nodo de base: nodo donde leer la reacción}."""
        ops = self.ops
        ops.model("basic", "-ndm", 2, "-ndf", 3)
        for n in frame.nodes:
            ops.node(n.id, n.x, n.y)
        supports = self._supports(frame, springs)
        for m in frame.masses:
            ops.mass(m.node_id, m.mass, m.mass, 0.0)
        ops.geomTransf("Linear", TRANSF_TAG)
        E = frame.material.elastic_modulus_kpa
        for e in frame.elements:
            ops.element("elasticBeamColumn", e.id, e.node_i, e.node_j,
                        e.section.area, E, e.section.inertia, TRANSF_TAG)
        return supports

    def _supports(self, frame: Frame2D, springs: FoundationSprings | None) -> dict[int, int]:
        ops, supports = self.ops, {}
        if springs is None:
            for n in frame.base_nodes:
                ops.fix(n.id, 1, 1, 1)
                supports[n.id] = n.id
            return supports
        ops.uniaxialMaterial("Elastic", MAT_KH, springs.horizontal)
        ops.uniaxialMaterial("Elastic", MAT_KV, springs.vertical)
        ops.uniaxialMaterial("Elastic", MAT_KR, springs.rocking)
        for n in frame.base_nodes:
            ground = SOIL_TAG_OFFSET + n.id
            ops.node(ground, n.x, n.y)
            ops.fix(ground, 1, 1, 1)
            ops.element("zeroLength", ground, ground, n.id, "-mat", MAT_KH, MAT_KV, MAT_KR, "-dir", 1, 2, 3)
            supports[n.id] = ground
        return supports

    def gravity_pattern(self, frame: Frame2D, tag: int, lateral: Sequence[StoryForce] = ()) -> None:
        ops = self.ops
        ops.timeSeries("Linear", tag)
        ops.pattern("Plain", tag, tag)
        for f in lateral:
            ops.load(frame.node_at(0, f.level).id, f.force, 0.0, 0.0)
        for e in frame.elements:
            if e.kind is ElementKind.BEAM and e.distributed_load:
                ops.eleLoad("-ele", e.id, "-type", "-beamUniform", e.distributed_load)

    def static_analysis(self) -> None:
        ops = self.ops
        ops.system("BandGeneral")
        ops.numberer("RCM")
        ops.constraints("Plain")
        ops.integrator("LoadControl", 1.0)
        ops.algorithm("Linear")
        ops.analysis("Static")
