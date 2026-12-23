"""Populate the global registry with published allometric equations.

This module is imported by ``pylometree.__init__`` and adds well-known
published equations to the singleton ``registry``.

To add your own equations:

    from pylometree.registry import registry, ModelEntry
    registry.register(ModelEntry(...))
"""

from __future__ import annotations

import math

from pylometree.models.biomass import chave2014, m1_dbh, m3_d2h, m4_dbh_height
from pylometree.models.crown import jucker2017_agb
from pylometree.models.hd import (
    chapman_richards,
    exponential_3p,
    gompertz,
    hyperbolic,
    log_linear,
    michaelis_menten,
    power_law,
)
from pylometree.models.volume import (
    height_from_age_pretzsch2025,
    volume_form_factor,
    volume_power_law,
)
from pylometree.registry.base import ModelEntry, registry

# ---------------------------------------------------------------------------
# Biomass – generic / pantropical
# ---------------------------------------------------------------------------

registry.register(
    ModelEntry(
        model_id="chave2014_pantropical",
        model_type="agb",
        equation_form="AGB = 0.0673 · (rho · DBH² · H)^0.976",
        response="agb",
        covariates=["dsob", "hst", "rho"],
        parameters={"a": 0.0673, "b": 0.976},
        fn=lambda dsob, hst, rho, **_: chave2014(dsob, hst, rho),
        species=[],
        region=["pantropical"],
        reference=(
            "Chave J et al. (2014) Improved allometric models to estimate "
            "the aboveground biomass of tropical trees.  Global Change "
            "Biology 20(10):3177-3190.  doi:10.1111/gcb.12629"
        ),
        pub_year=2014,
        units={"agb": "kg", "dsob": "cm", "hst": "m", "rho": "g/cm3"},
        d_min=5.0,
        d_max=212.0,
        notes="n=4004 trees, 58 sites, pantropical.",
    )
)

# ---------------------------------------------------------------------------
# Crown-based AGB – Jucker et al. 2017
# ---------------------------------------------------------------------------

registry.register(
    ModelEntry(
        model_id="jucker2017_crown_agb",
        model_type="crown_agb",
        equation_form="AGB = a · (H · CD)^b · exp(0.204²/2), CD = 2·sqrt(CA/π)",
        response="agb",
        covariates=["hst", "crown_area"],
        parameters={"a": 0.016, "b": 2.013},
        fn=lambda hst, crown_area, **_: jucker2017_agb(hst, crown_area),
        species=[],
        region=[],
        reference=(
            "Jucker T, Caspersen J, Chave J, et al. (2017) Allometric "
            "equations for integrating remote sensing imagery into forest "
            "monitoring programmes.  Global Change Biology 23(1):177-190. "
            "doi:10.1111/gcb.13388"
        ),
        pub_year=2017,
        units={"agb": "kg", "hst": "m", "crown_area": "m2"},
        notes=(
            "Global crown-based (Eq. 7), angiosperm coefficients; requires only H "
            "and crown area. Gymnosperms: jucker2017_agb(..., gymnosperm=True)."
        ),
    )
)

# ---------------------------------------------------------------------------
# Musa balbisiana – Laskar et al. 2020
# ---------------------------------------------------------------------------


def _musa_agb(dsob, hst, **_):
    from pylometree.models.biomass import musa_agb

    return musa_agb(dsob, hst)


registry.register(
    ModelEntry(
        model_id="laskar2020_musa_agb",
        model_type="agb",
        equation_form="AGB = exp(-4.54 + 0.874·ln(D²H)) × CF(1.06)",
        response="agb",
        covariates=["dsob", "hst"],
        parameters={"log_a": -4.54, "b": 0.874, "cf": 1.06},
        fn=_musa_agb,
        species=["Musa balbisiana"],
        region=["tropical_asia"],
        reference=(
            "Laskar S Y et al. (2020) Allometric models for estimating "
            "biomass of wild Musa balbisiana.  Journal of Environmental "
            "Management."
        ),
        pub_year=2020,
        units={"agb": "kg", "dsob": "cm", "hst": "m"},
        notes="NSUR additive system.  D²H composite.  Sample n=240 plants.",
    )
)

# ---------------------------------------------------------------------------
# H-D models
# ---------------------------------------------------------------------------

registry.register(
    ModelEntry(
        model_id="chapman_richards_generic_hd",
        model_type="hd",
        equation_form="H = a·(1 - exp(-b·D))^c",
        response="hst",
        covariates=["dsob"],
        parameters={"a": 30.0, "b": 0.05, "c": 1.0},
        fn=lambda dsob, a, b, c, **_: chapman_richards(dsob, a, b, c),
        species=[],
        region=[],
        reference="Richards (1959); Chapman (1961)",
        pub_year=1961,
        units={"hst": "m", "dsob": "cm"},
        notes="Generic form; parameters to be fitted to local data.",
    )
)

registry.register(
    ModelEntry(
        model_id="laskar2020_musa_hd_exponential",
        model_type="hd",
        equation_form="H = a - b·exp(-c·D)",
        response="hst",
        covariates=["dsob"],
        parameters={"a": 5.21, "b": 4.88, "c": 0.25},
        fn=lambda dsob, a, b, c, **_: exponential_3p(dsob, a, b, c),
        species=["Musa balbisiana"],
        region=["tropical_asia"],
        reference="Laskar S Y et al. (2020) Allometry of wild Musa balbisiana.",
        pub_year=2020,
        units={"hst": "m", "dsob": "cm"},
        notes="Best-fit H-D model for Musa; AICw=0.57.",
    )
)

# ---------------------------------------------------------------------------
# Height-age with site index and stand density – Pretzsch et al. 2025
# ---------------------------------------------------------------------------

from pylometree.models.volume import PRETZSCH2025_PARAMS


def _make_height_age_fn(species: str):
    """Factory to avoid closure-capture issues in the loop below."""
    return lambda age, si, sdi: height_from_age_pretzsch2025(age, species, si, sdi)


for _sp, _pars in PRETZSCH2025_PARAMS.items():
    _sp_safe = _sp.lower().replace(" ", "_")
    registry.register(
        ModelEntry(
            model_id=f"pretzsch2025_{_sp_safe}_height_age",
            model_type="height_age",
            equation_form="H = (a·ln(SI) + b·ln(SDI))·(1 - exp(c·t))^d",
            response="hst",
            covariates=["age", "si", "sdi"],
            parameters=_pars,
            fn=_make_height_age_fn(_sp),
            species=[_sp],
            region=["temperate_europe"],
            reference=(
                "Pretzsch H, Toraño Caicoya A, del Río M (2025) Estimating tree age "
                "depending on tree height. Trees 39:113. "
                "doi:10.1007/s00468-025-02692-0"
            ),
            pub_year=2025,
            units={"hst": "m", "age": "years", "si": "m at age 100", "sdi": "trees/ha"},
            notes="Table 3 as printed (c rounded); pre-dominant and dominant trees.",
        )
    )

# ---------------------------------------------------------------------------
# Aboveground biomass – Zianis et al. 2005, European species
# ---------------------------------------------------------------------------
#
# Transcribed from Appendix A of Silva Fennica Monographs 4 (doi:10.14214/sf.sfm4),
# an open-access compilation of 607 published European biomass equations.
#
# Only entries meeting all of the following are included:
#   * component AB  = total aboveground biomass (not ABW, branch, foliage, ...)
#   * form M1 (a*D^b) or M4 (a*D^b*H^c)
#   * biomass in kg, D in cm, H in m
#
# `eqNNN` in each model_id is the equation number in Appendix A, so every entry
# can be checked against the source. `d_min`/`d_max` carry the fitted DBH range (None where
# the source does not report one) because it decides whether an equation may be
# applied to a given stand; `notes` carries the sample size, r2 and the country.
#
# Species with NO qualifying equation in the monograph -- Quercus robur,
# Quercus petraea, Abies alba and Larix decidua -- are deliberately absent
# rather than approximated by a congener.

_ZIANIS_REF = (
    "Zianis D, Muukkonen P, Mäkipää R, Mencuccini M (2005) Biomass and stem "
    "volume equations for tree species in Europe. Silva Fennica Monographs 4, "
    "63 p. doi:10.14214/sf.sfm4"
)


def _m1(a: float, b: float):
    return lambda dsob, **_: m1_dbh(dsob, a=a, b=b)


def _m4(a: float, b: float, c: float):
    return lambda dsob, hst, **_: m4_dbh_height(dsob, hst, a=a, b=b, c=c)


_ZIANIS_AGB = [
    # (eq_no, species, a, b, c or None, d_min, d_max, notes); None = not reported
    (88, "Fagus sylvatica", 0.453, 2.139, None, 5.7, 62.1,
     "n=20, r2=0.974, Czech Republic. Widest fitted DBH range "
     "of the beech entries."),
    (91, "Fagus sylvatica", 0.0798, 2.601, None, None, None,
     "n=38, r2=0.988, Netherlands."),
    (92, "Fagus sylvatica", 0.1315, 2.4321, None, 4.0, 34.5,
     "n=7, r2=0.98, Spain. Small sample."),
    (90, "Fagus sylvatica", 0.0306, 2.347, 0.590, None, None,
     "n=38, r2=0.991, Netherlands. Highest r2 of the "
     "beech entries and uses height as well as diameter."),
    (141, "Picea abies", 0.57669, 1.964, None, 11.0, 47.0,
     "n=17, r2=0.967, Czech Republic."),
    (151, "Picea abies", 0.2465, 2.12, -0.167, 2.7, 27.9,
     "n=16, r2=0.981, Iceland. Fitted on small trees at a "
     "marginal site; the negative height exponent is unusual."),
    (334, "Pinus sylvestris", 0.1182, 2.3281, None, 2.0, 16.0,
     "r2=0.98, Czech Republic. Sapling/pole stage only -- do not "
     "apply to mature stands."),
    (328, "Pinus sylvestris", 0.1599, 2.2060, None, 2.0, 6.0,
     "r2=0.94, Czech Republic. Saplings only."),
    (526, "Pseudotsuga menziesii", 0.111, 2.397, None, 5.0, None,
     "Netherlands."),
]

for _no, _sp, _a, _b, _c, _dmin, _dmax, _note in _ZIANIS_AGB:
    _slug = _sp.lower().replace(" ", "_")
    registry.register(
        ModelEntry(
            model_id=f"zianis2005_eq{_no}_{_slug}_agb",
            model_type="agb",
            equation_form="AGB = a · D^b" if _c is None else "AGB = a · D^b · H^c",
            response="agb",
            covariates=["dsob"] if _c is None else ["dsob", "hst"],
            parameters={"a": _a, "b": _b} if _c is None else {"a": _a, "b": _b, "c": _c},
            fn=_m1(_a, _b) if _c is None else _m4(_a, _b, _c),
            species=[_sp],
            region=["temperate_europe"],
            reference=_ZIANIS_REF,
            pub_year=2005,
            units={"agb": "kg", "dsob": "cm"} if _c is None
            else {"agb": "kg", "dsob": "cm", "hst": "m"},
            d_min=_dmin,
            d_max=_dmax,
            notes=f"Appendix A eq. {_no}. Total aboveground biomass (AB). {_note}",
        )
    )

# ---------------------------------------------------------------------------
# Aboveground biomass – Forrester et al. 2017, generalized European equations
# ---------------------------------------------------------------------------
#
# Transcribed from Table A.5 of the authors' published database
# (doi:10.17632/4jytx9s44j.1), the appendix to Forrester DI et al. (2017),
# For. Ecol. Manage. 396:160-175, doi:10.1016/j.foreco.2017.04.011.
#
# Only the diameter-only form (the paper's equation 3) is taken:
#
#     ln(B) = ln(b0) + beta * ln(d)      =>      B = exp(ln(b0)) * d^beta * CF
#
# CF is the Baskerville correction factor for back-transforming a log-log fit;
# it is folded into `a` so the entry is a plain power law usable through
# `m1_dbh`. `parameters` keeps ln_b0, beta and cf alongside the folded `a` so
# every value can be checked against the source table.
#
# These supersede the Zianis entries for the species they share. They are fitted
# over far wider diameter ranges (Picea 1-82 cm against Zianis' 11-47 cm) on much
# larger samples (Picea n=576 against n=17), which removes most of the
# extrapolation problem, and they cover Abies alba, Larix decidua and
# Quercus robur, for which Zianis has no aboveground equation at all.
#
# Units confirmed from the source table's own "d range (cm)" column and by
# cross-check against German NFI stem volume x wood density.

_FORRESTER_REF = (
    "Forrester DI, Tachauer IHH, Annighoefer P, Barbeito I, Pretzsch H, "
    "Ruiz-Peinado R, Stark H, Vacchiano G, Zlatanov T, Chakraborty T, Saha S, "
    "Sileshi GW (2017) Generalized biomass and leaf area allometric equations "
    "for European tree species incorporating stand structure, tree age and "
    "climate. Forest Ecology and Management 396:160-175. "
    "doi:10.1016/j.foreco.2017.04.011. Coefficients from Table A.5 of the "
    "accompanying database, doi:10.17632/4jytx9s44j.1"
)

# (species, ln_b0, beta, cf, n, r2, d_min, d_max)
_FORRESTER_AGB = [
    ("Abies alba",      -2.3958, 2.4497, 1.00068043755297, 132, 0.9795,  5.7, 57.7),
    ("Fagus sylvatica", -1.6594, 2.3589, 0.996923865219428, 330, 0.9812, 1.0, 84.0),
    ("Larix decidua",   -1.6512, 2.2312, 1.02915947159889, 165, 0.9800,  4.0, 90.1),
    ("Picea abies",     -1.8865, 2.3034, 1.05914076643193, 576, 0.9854,  1.0, 82.0),
    ("Quercus robur",   -2.6840, 2.7274, 1.0227726239165,   66, 0.9191,  5.9, 67.5),
]

for _sp, _lnb0, _beta, _cf, _n, _r2, _dmin, _dmax in _FORRESTER_AGB:
    _a = math.exp(_lnb0) * _cf
    _slug = _sp.lower().replace(" ", "_")
    registry.register(
        ModelEntry(
            model_id=f"forrester2017_{_slug}_agb",
            model_type="agb",
            equation_form="AGB = exp(ln_b0) · CF · D^beta",
            response="agb",
            covariates=["dsob"],
            parameters={"a": _a, "b": _beta, "ln_b0": _lnb0, "cf": _cf},
            fn=_m1(_a, _beta),
            species=[_sp],
            region=["europe"],
            reference=_FORRESTER_REF,
            pub_year=2017,
            units={"agb": "kg", "dsob": "cm"},
            d_min=_dmin,
            d_max=_dmax,
            notes=(
                f"Table A.5, diameter-only form (eq. 3). n={_n}, R2={_r2}. "
                f"Generalized across Europe rather "
                f"than a single country. CF={_cf:.6f} folded into a."
            ),
        )
    )


# Forrester et al. (2017) leaf area, from the same Table A.5 and the same
# diameter-only form (eq. 3) as the AGB entries above. The paper's title says
# "biomass AND LEAF AREA"; only the biomass half had been registered.
#
# ONE-SIDED (projected) area, which is what makes these comparable to a leaf
# area measured off mesh geometry. The workbook never states the convention in
# words, but its own Table A.1 settles it: conifer specific leaf area runs
# Pinus sylvestris 4.16, Picea abies 5.26, Pseudotsuga menziesii 5.74 m2/kg
# (medians). All-sided values for those species are 2.5-3x higher, so these are
# projected. Getting this wrong would scale every conifer target by ~3x.
#
# Abies alba has NO leaf-area equation in the source -- only biomass -- so the
# pooled `forrester2017_conifers_la` stands in for it. That pooled equation at
# d=18 cm gives 38.6 m2, the silver-fir target growpy's crown-density
# calibration has been quoting.
#
# Quercus petraea and Q. robur share one fit in the source; it is registered
# once, listing both. Douglas fir is spelled "Pseudotuga menziesii" in the
# workbook -- a typo there, corrected here.

_SPECIES_FIT = "Species-specific fit."
_POOLED_FIT = "Pooled fit, for a species with no leaf-area equation of its own."

# (species, ln_b0, beta, cf, n, r2, d_min, d_max, scope note)
_FORRESTER_LA = [
    (["Betula pendula"], -1.2126, 1.5839, 1.124239, 66, 0.8618, 1.0, 14.0, _SPECIES_FIT),
    (["Fagus sylvatica"], -1.419, 1.8909, 1.097594, 330, 0.8707, 0.8, 73.0, _SPECIES_FIT),
    (["Fraxinus excelsior"], -1.9073, 2.3915, 0.792654, 158, 0.8162, 0.1, 69.3, _SPECIES_FIT),
    (["Larix decidua"], -1.3776, 1.7507, 0.957285, 132, 0.907, 4.0, 90.0, _SPECIES_FIT),
    (["Picea abies"], -1.3434, 1.857, 1.011095, 1007, 0.9025, 1.0, 76.4, _SPECIES_FIT),
    (["Pinus sylvestris"], -2.065, 1.746, 1.009605, 848, 0.8573, 1.0, 61.7, _SPECIES_FIT),
    (["Prunus avium"], -2.4215, 1.42, 1.001107, 66, 0.9462, 1.0, 10.0, _SPECIES_FIT),
    (["Pseudotsuga menziesii"], -1.6095, 1.9025, 0.970451, 1385, 0.8579, 1.0, 163.0, _SPECIES_FIT),
    (
        ["Quercus robur", "Quercus petraea"],
        -1.7839, 2.1375, 0.966327, 99, 0.9108, 5.9, 67.5,
        _SPECIES_FIT,
    ),
    ([], -1.8155, 1.8971, 0.984659, 3844, 0.8212, 1.0, 163.0, _POOLED_FIT),
    ([], -1.5623, 1.8628, 1.066264, 1758, 0.8018, 0.1, 88.2, _POOLED_FIT),
    ([], -1.7192, 1.8832, 1.010284, 5602, 0.8207, 0.1, 163.0, _POOLED_FIT),
]

# Model-id slugs, in the order of _FORRESTER_LA: the species-specific fits take
# their species' name, the three pooled fits their grouping.
_FORRESTER_LA_SLUGS = [
    "betula_pendula",
    "fagus_sylvatica",
    "fraxinus_excelsior",
    "larix_decidua",
    "picea_abies",
    "pinus_sylvestris",
    "prunus_avium",
    "pseudotsuga_menziesii",
    "quercus_robur",
    "conifers",
    "broadleaved",
    "all_species",
]

for _slug, _row in zip(_FORRESTER_LA_SLUGS, _FORRESTER_LA, strict=True):
    _sps, _lnb0, _beta, _cf, _n, _r2, _dmin, _dmax, _scope = _row
    _a = math.exp(_lnb0) * _cf
    registry.register(
        ModelEntry(
            model_id=f"forrester2017_{_slug}_la",
            model_type="leaf_area",
            equation_form="LA = exp(ln_b0) * CF * D^beta",
            response="leaf_area",
            covariates=["dsob"],
            # d_min/d_max are the source's own fitted diameter range, so a
            # caller can test for extrapolation (`in_range`). It matters here:
            # Prunus avium was fitted over d 1-10 cm and Betula pendula over
            # 1-14 cm, so a mature tree is well outside both, and a power law
            # does not degrade gently.
            parameters={"a": _a, "b": _beta, "ln_b0": _lnb0, "cf": _cf},
            d_min=_dmin,
            d_max=_dmax,
            fn=_m1(_a, _beta),
            species=list(_sps),
            region=["europe"],
            reference=_FORRESTER_REF,
            pub_year=2017,
            units={"leaf_area": "m2", "dsob": "cm"},
            notes=(
                f"Table A.5, diameter-only form (eq. 3). {_scope} "
                f"n={_n}, R2={_r2}. ONE-SIDED "
                f"(projected) leaf area. CF={_cf:.6f} folded into a."
            ),
        )
    )
