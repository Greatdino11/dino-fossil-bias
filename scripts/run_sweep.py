"""Run one or more scenarios and write results/<scenario>.parquet.

Examples:
    uv run python scripts/run_sweep.py S1_full                       # full size from scenarios.yaml
    uv run python scripts/run_sweep.py S0_null S1_full --points 500 --replicates 2   # pilot
"""

import argparse
from pathlib import Path

from dinosim.sweep import RESULTS_DIR, run_scenario


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenarios", nargs="+")
    ap.add_argument("--points", type=int, help="override n_points from scenarios.yaml")
    ap.add_argument("--replicates", type=int, help="override replicates from scenarios.yaml")
    ap.add_argument("--jobs", type=int, default=-1, help="parallel workers (-1 = all cores)")
    ap.add_argument("--out", type=Path, default=RESULTS_DIR)
    args = ap.parse_args()
    for scenario in args.scenarios:
        run_scenario(scenario, args.points, args.replicates, args.jobs, args.out)


if __name__ == "__main__":
    main()
