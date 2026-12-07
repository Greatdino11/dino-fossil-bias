"""Parameter-space sampling: read params.yaml, apply scenario overrides, draw a Latin hypercube.

params.yaml is a nested mapping. A leaf is one of:
  * a number or string                       -> fixed value
  * {dist: uniform|loguniform, low, high}    -> continuous, sampled
  * {dist: choice, values: [...]}            -> categorical, sampled
  * {dist: fixed, value: x}                  -> fixed value
Keys named `source` are documentation and are skipped. Parameters are addressed by dotted
paths, e.g. "stressors.flood.rate" or "taphonomy.base_burial_rate.upland".
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from scipy.stats import qmc

CONFIG_DIR = Path(__file__).resolve().parents[2] / "config"
SAMPLED = ("uniform", "loguniform", "choice")


def load_yaml(path: str | Path) -> dict:
    with open(path) as f:
        return yaml.safe_load(f)


def _is_spec(node: Any) -> bool:
    return isinstance(node, Mapping) and "dist" in node


def flatten(tree: Mapping, prefix: str = "") -> dict[str, Any]:
    """Nested config -> {dotted.path: leaf spec or fixed value}."""
    out: dict[str, Any] = {}
    for key, node in tree.items():
        if key == "source":
            continue
        path = f"{prefix}{key}"
        if _is_spec(node) or not isinstance(node, Mapping):
            out[path] = node
        else:
            out.update(flatten(node, f"{path}."))
    return out


def _normalize(spec: Any) -> Any:
    if _is_spec(spec):
        if spec["dist"] not in (*SAMPLED, "fixed"):
            raise ValueError(f"unknown dist {spec['dist']!r}")
        if spec["dist"] == "fixed":
            return spec["value"]
        return {k: v for k, v in spec.items() if k != "source"}
    return spec


def build_space(params: Mapping, overrides: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Flattened parameter space with scenario overrides applied."""
    space = {k: _normalize(v) for k, v in flatten(params).items()}
    for path, value in (overrides or {}).items():
        if path not in space:
            raise KeyError(f"override {path!r} does not match any parameter")
        space[path] = _normalize(value)
    return space


def _transform(u: np.ndarray, spec: Mapping) -> np.ndarray:
    dist = spec["dist"]
    if dist == "uniform":
        return spec["low"] + u * (spec["high"] - spec["low"])
    if dist == "loguniform":
        lo, hi = np.log(spec["low"]), np.log(spec["high"])
        return np.exp(lo + u * (hi - lo))
    values = np.asarray(spec["values"], dtype=object)
    return values[np.minimum((u * len(values)).astype(int), len(values) - 1)]


def sample(space: Mapping[str, Any], n_points: int, seed: int) -> pd.DataFrame:
    """Latin hypercube over every sampled parameter; fixed parameters are constant columns."""
    sampled = [k for k, v in space.items() if _is_spec(v)]
    columns: dict[str, Any] = {}
    if sampled:
        u = qmc.LatinHypercube(d=len(sampled), seed=seed).random(n_points)
        for j, key in enumerate(sampled):
            columns[key] = _transform(u[:, j], space[key])
    for key, value in space.items():
        if key not in columns:
            columns[key] = [value] * n_points
    df = pd.DataFrame(columns)[list(space)]
    df.insert(0, "point_id", np.arange(n_points))
    return df


def apply_overrides(points: pd.DataFrame, overrides: Mapping[str, Any] | None, seed: int) -> pd.DataFrame:
    """Apply scenario overrides to already-sampled points.

    Fixed overrides replace a column; distribution overrides re-draw just that column. Every
    other column is untouched, so scenarios share the same base points (common random numbers)
    and differ ONLY in what the scenario changes.
    """
    points = points.copy()
    rng = np.random.default_rng(seed)
    for path, value in (overrides or {}).items():
        if path not in points.columns:
            raise KeyError(f"override {path!r} does not match any parameter")
        value = _normalize(value)
        points[path] = _transform(rng.random(len(points)), value) if _is_spec(value) else [value] * len(points)
    return points


def scenario_points(scenario: str, n_points: int | None = None, seed: int = 20261207,
                    params_path: str | Path | None = None, scenarios_path: str | Path | None = None) -> pd.DataFrame:
    """Points for a named scenario: the shared base sample, first n rows, with overrides applied."""
    params = load_yaml(params_path or CONFIG_DIR / "params.yaml")
    scenarios = load_yaml(scenarios_path or CONFIG_DIR / "scenarios.yaml")
    sc = scenarios[scenario]
    n = n_points or sc["n_points"]
    base_n = max(n, *(s["n_points"] for s in scenarios.values()))
    base = sample(build_space(params), base_n, seed).head(n)
    return apply_overrides(base, sc.get("overrides"), seed + 1)
