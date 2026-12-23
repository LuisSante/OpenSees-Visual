import pytest

from opensees_visual.domain.checks import CheckStatus
from opensees_visual.domain.checks.base import status_for
from opensees_visual.domain.postprocessing import max_moment


def test_max_moment_simply_supported_beam():
    # viga simplemente apoyada, w = -10 kN/m, L = 6 m: Vi = 30, Mi = 0 → M máx = wL²/8 = 45
    assert max_moment((0, 30, 0, 0, 30, 0), -10, 6) == pytest.approx(45)


def test_max_moment_without_load_is_at_an_end():
    # extremos en equilibrio: M(0) = -10, M(6) = -10 + 5·6 = 20
    assert max_moment((0, 5, 10, 0, -5, 20), 0, 6) == pytest.approx(20)


@pytest.mark.parametrize(
    ("value", "limit", "expected"),
    [
        (0.5, 1.0, CheckStatus.OK),
        (0.9, 1.0, CheckStatus.WARN),
        (1.1, 1.0, CheckStatus.FAIL),
        (5.0, None, CheckStatus.NOT_APPLICABLE),
    ],
)
def test_status_thresholds(value, limit, expected):
    assert status_for(value, limit) is expected
