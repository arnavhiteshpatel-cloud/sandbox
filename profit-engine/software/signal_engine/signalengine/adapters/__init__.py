"""Source adapters. Each adapter exposes run(con, cfg, since, until, fetch=...) -> dict(stats).

`fetch` is injectable so tests run offline against recorded fixtures."""
from . import arcgis, fmcsa, socrata, usaspending

ADAPTERS = {
    "socrata": socrata.run,
    "arcgis": arcgis.run,
    "usaspending_awards": usaspending.run,
    "fmcsa_census": fmcsa.run,
}
