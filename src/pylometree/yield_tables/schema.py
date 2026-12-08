"""Resolved yield table data container."""

from dataclasses import dataclass


@dataclass
class YieldTableData:
    """Resolved yield table data for a single species and yield class."""

    ages: list[float]
    heights: list[float]
    dbhs: list[float]
    title: str
    source: str
    yield_class: float | None = None
    table_id: int | None = None
    species_latin: str = ""
    region: str = ""
    management: str = ""
    site_index: float | None = None
    h50: float | None = None
    # Set when this table was resolved through SPECIES_PROXIES rather than for
    # the species actually asked for -- holds that requested standardized name.
    # Without it a proxied table is indistinguishable from a real one
    # downstream, and a caller can silently publish another species' curve.
    proxy_for: str = ""
