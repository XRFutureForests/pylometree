"""Registry entries against their published sources (Design rule 8).

Zianis 2005 rows are transcribed from Appendix A of Silva Fennica Monographs 4
(eq. no -> a, b, c, fitted D range cm).  Chave 2014 and Jucker 2017 use the
equation printed in the paper.  Not covered, because no source text is in the
literature collection: Forrester 2017 Table A.5 (a Mendeley dataset), Laskar
2020, the generic Chapman-Richards.  Pretzsch 2025 is in test_volume_models.py.
"""

import math

import pytest

from pylometree.registry import ModelEntry, registry

# eq no: (species slug, a, b, c, d_min, d_max); None = not reported in the source
ZIANIS = {
    88: ("fagus_sylvatica", 0.453, 2.139, None, 5.7, 62.1),
    90: ("fagus_sylvatica", 0.0306, 2.347, 0.590, None, None),
    91: ("fagus_sylvatica", 0.0798, 2.601, None, None, None),
    92: ("fagus_sylvatica", 0.1315, 2.4321, None, 4.0, 34.5),
    141: ("picea_abies", 0.57669, 1.964, None, 11.0, 47.0),
    151: ("picea_abies", 0.2465, 2.12, -0.167, 2.7, 27.9),
    328: ("pinus_sylvestris", 0.1599, 2.2060, None, 2.0, 6.0),
    334: ("pinus_sylvestris", 0.1182, 2.3281, None, 2.0, 16.0),
    526: ("pseudotsuga_menziesii", 0.111, 2.397, None, 5.0, None),
}


@pytest.mark.parametrize("no", ZIANIS)
def test_zianis_entry_matches_appendix_a(no):
    slug, a, b, c, d_min, d_max = ZIANIS[no]
    e = registry.get(f"zianis2005_eq{no}_{slug}_agb")
    assert (e.d_min, e.d_max) == (d_min, d_max)
    d, h = 20.0, 18.0
    want = a * d**b * (1 if c is None else h**c)
    got = e.predict(dsob=d, hst=h) if c is not None else e.predict(dsob=d)
    assert got == pytest.approx(want, rel=1e-9)


def test_chave2014_hand_worked():
    # 0.0673 * (0.6 * 25^2 * 22)^0.976 = 0.0673 * 8250^0.976 = 447.2 kg
    e = registry.get("chave2014_pantropical")
    assert e.predict(dsob=25.0, hst=22.0, rho=0.6) == pytest.approx(447.2, abs=0.1)
    assert (e.d_min, e.d_max) == (5.0, 212.0)  # "from 5 to 212 cm"


def test_jucker2017_hand_worked():
    # 0.016 * (H*CD)^2.013 * exp(0.204^2/2); H=20, CA=50 -> CD=2*sqrt(50/pi)=7.979
    e = registry.get("jucker2017_crown_agb")
    cd = 2 * math.sqrt(50 / math.pi)
    want = 0.016 * (20 * cd) ** 2.013 * math.exp(0.204**2 / 2)
    assert e.predict(hst=20.0, crown_area=50.0) == pytest.approx(want, rel=1e-9)
    assert want == pytest.approx(444.4, abs=0.1)


def test_every_entry_range_is_consistent():
    for model_id in registry.list_ids():
        e = registry.get(model_id)
        if e.d_min is not None and e.d_max is not None:
            assert 0 < e.d_min < e.d_max, model_id


def _entry(**kw):
    return ModelEntry("m", "agb", "f", "agb", ["dsob"], {}, lambda **_: 0.0, **kw)


def test_in_range_bounds_and_open_ends():
    e = _entry(d_min=5.0, d_max=60.0)
    assert e.in_range(5.0) and e.in_range(60.0)
    assert not e.in_range(4.9) and not e.in_range(60.1)
    assert _entry(d_min=5.0).in_range(500.0)
    assert _entry().in_range(0.1)


@pytest.mark.parametrize("kw", [{"d_min": 10.0, "d_max": 10.0}, {"d_min": 20.0, "d_max": 5.0}, {"d_min": -1.0}])
def test_bad_range_rejected(kw):
    with pytest.raises(ValueError):
        _entry(**kw)


def test_range_in_to_dict():
    assert _entry(d_min=1.0, d_max=2.0).to_dict()["d_max"] == 2.0
