"""Outcome metrics comparing the gregarious and solitary species of one paired run."""

from __future__ import annotations

import numpy as np


def representation_ratio(
    fossils_greg: np.ndarray | float,
    deaths_greg: np.ndarray | float,
    fossils_sol: np.ndarray | float,
    deaths_sol: np.ndarray | float,
) -> np.ndarray:
    """R = per-capita fossil yield of the gregarious species / that of the solitary one.

    Equivalent to (gregarious share of fossils) / (gregarious share of deaths).
    R = 1 means no bias. Undefined (NaN) when either species leaves no fossils or no deaths;
    those runs are counted separately in the analysis rather than dropped silently.
    """
    fg, dg, fs, ds = (np.asarray(x, dtype=float) for x in (fossils_greg, deaths_greg, fossils_sol, deaths_sol))
    with np.errstate(divide="ignore", invalid="ignore"):
        r = (fg / dg) / (fs / ds)
    return np.where((fg > 0) & (fs > 0) & (dg > 0) & (ds > 0), r, np.nan)


def log_representation_ratio(*args: np.ndarray | float) -> np.ndarray:
    """Natural log of R: 0 = no bias, symmetric for over- and underrepresentation."""
    return np.log(representation_ratio(*args))
