import pytest

from opensees_visual.domain.builders import FrameBuilder
from opensees_visual.domain.model import ElementKind, RectangularSection
from opensees_visual.errors import DomainError


def test_counts_and_numbering(frame):
    assert len(frame.nodes) == 5 * 4
    assert sum(e.kind is ElementKind.COLUMN for e in frame.elements) == 4 * 4
    assert sum(e.kind is ElementKind.BEAM for e in frame.elements) == 4 * 3
    assert frame.elevations == pytest.approx((0, 3.5, 6.5, 9.5, 12.5))
    assert frame.roof_node.id == 17 and frame.node_at(3, 0).id == 4


def test_beams_carry_gravity_downwards(frame):
    beams = [e for e in frame.elements if e.kind is ElementKind.BEAM]
    assert all(e.distributed_load == -25.0 for e in beams)


def test_masses_use_tributary_length(frame):
    masses = {m.node_id: m.mass for m in frame.masses}
    assert masses[frame.node_at(1, 1).id] == pytest.approx(2 * masses[frame.node_at(0, 1).id])


def test_section_override(spec):
    from dataclasses import replace

    frame = FrameBuilder().build(replace(spec, section_overrides={1: RectangularSection(0.6, 0.6)}))
    assert frame.elements[0].section.b == 0.6 and frame.elements[0].overridden
    assert not frame.elements[1].overridden


def test_override_of_unknown_element_is_rejected(spec):
    from dataclasses import replace

    with pytest.raises(DomainError):
        FrameBuilder().build(replace(spec, section_overrides={999: RectangularSection(0.6, 0.6)}))
