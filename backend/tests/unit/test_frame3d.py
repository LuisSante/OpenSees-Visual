import pytest

from opensees_visual.domain.builders import Building3DSpec, Frame3DBuilder
from opensees_visual.domain.loads.lateral3d import seismic_case, wind_case
from opensees_visual.domain.model import Concrete, ElementKind3D, Footing, RectangularSection
from opensees_visual.domain.norms import e030
from opensees_visual.domain.soil import get_soil
from opensees_visual.domain.soil.springs3d import springs_3d
from opensees_visual.errors import DomainError


def make_spec(**kw) -> Building3DSpec:
    base = dict(
        stories=3,
        bays_x=2,
        bays_y=1,
        span_x=6.0,
        span_y=5.0,
        story_height=3.0,
        first_story_height=3.5,
        concrete=Concrete(28),
        column_section=RectangularSection(0.5, 0.5),
        beam_section=RectangularSection(0.3, 0.55),
        floor_load=5.0,
    )
    return Building3DSpec(**(base | kw))


def test_counts_and_numbering():
    f = Frame3DBuilder().build(make_spec())
    assert len(f.nodes) == 4 * 3 * 2
    kinds = [e.kind for e in f.elements]
    assert kinds.count(ElementKind3D.COLUMN) == 3 * 6
    assert kinds.count(ElementKind3D.BEAM_X) == 3 * 2 * 2
    assert kinds.count(ElementKind3D.BEAM_Y) == 3 * 3 * 1
    n = f.node_at(2, 1, 3)
    assert (n.x, n.y, n.z) == (12.0, 5.0, 9.5)


def test_floor_load_goes_entirely_to_beams_and_mass():
    f = Frame3DBuilder().build(make_spec())
    beam_load = sum(e.distributed_load * f.element_length(e) for e in f.elements)
    assert beam_load == pytest.approx(f.total_weight)
    assert sum(d.mass for d in f.diaphragms) * 9.81 == pytest.approx(f.total_weight)


def test_mass_eccentricity_moves_master_node():
    f = Frame3DBuilder().build(make_spec(mass_eccentricity=0.1))
    assert f.diaphragms[0].x == pytest.approx(6.0 + 1.2)
    with pytest.raises(DomainError):
        make_spec(mass_eccentricity=0.5)


def test_seismic_base_shear_and_wind_facade():
    f = Frame3DBuilder().build(make_spec())
    params = e030.SeismicParameters(4, "S1", e030.USES["vivienda"], e030.SYSTEMS["porticos"])
    weight = 4.5 * f.length_x * f.length_y
    case = seismic_case(f, "x", params, 0.3, weight)
    assert sum(s.force for s in case.forces) == pytest.approx(0.45 * 2.5 / 8 * weight * f.stories)
    assert case.at_mass_center
    assert case.accidental == pytest.approx(0.05 * f.length_y)  # 5 % de la dimensión perpendicular a X
    assert seismic_case(f, "y", params, 0.3, weight).accidental == pytest.approx(0.05 * f.length_x)
    wx, wy = wind_case(f, "x", 75), wind_case(f, "y", 75)
    ratio = sum(s.force for s in wx.forces) / sum(s.force for s in wy.forces)
    assert ratio == pytest.approx(f.length_y / f.length_x)  # fachada expuesta perpendicular a la dirección


def test_springs_3d():
    assert springs_3d(Footing(2, 2), get_soil("rigid")) is None
    sq = springs_3d(Footing(2, 2), get_soil("medium"))
    assert sq.rocking_x == pytest.approx(sq.rocking_y)
    long = springs_3d(Footing(2, 4), get_soil("medium"))  # L = 4 m en Y: más rígida al giro alrededor de X
    assert long.rocking_x > long.rocking_y


def test_section_weak_axis_and_torsion():
    s = RectangularSection(0.3, 0.6)
    assert s.inertia_weak == pytest.approx(0.6 * 0.3**3 / 12)
    assert 0 < s.torsion_constant < s.inertia + s.inertia_weak
