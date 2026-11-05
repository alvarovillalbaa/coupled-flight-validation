"""Standalone CLI: local files in, explicit JSON result out."""

import argparse
import json
from pathlib import Path
from .model import ARMS, simulate
from .evidence import compare_observations, validate_model


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("simulate")
    run.add_argument("--scenario", required=True, type=Path)
    run.add_argument("--model", required=True, type=Path)
    run.add_argument("--graph", required=True, type=Path)
    run.add_argument("--arm", choices=ARMS, default="coupled")
    run.add_argument("--step-s", type=float, default=0.5)
    run.add_argument("--solver", choices=("euler", "rk4"), default="euler")
    compare = sub.add_parser("compare")
    compare.add_argument("--prediction", type=Path, required=True)
    compare.add_argument("--observation", type=Path, required=True)
    compare.add_argument("--allowed-error-m", type=float, required=True)
    compare.add_argument("--calibration-campaign", action="append", default=[])
    args = parser.parse_args()
    read = lambda p: json.loads(p.read_text())
    try:
        if args.command == "simulate":
            card = read(args.model)
            validate_model(card)
            result = simulate(read(args.scenario), card["parameters"], read(args.graph), args.arm, args.step_s, args.solver)
        else:
            result = compare_observations(read(args.prediction), read(args.observation), args.calibration_campaign, args.allowed_error_m)
    except (ValueError, KeyError, OSError, ArithmeticError) as exc:
        parser.exit(2, str(exc) + "\n")
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
