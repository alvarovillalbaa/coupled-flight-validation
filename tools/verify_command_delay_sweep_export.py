"""Replay and independently audit the integer command-delay successor."""

import argparse
import json
from pathlib import Path
import sys

import verify_command_delay_export as export


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    export.STUDY = export.OWNER / "successors/command-delay-v1.1"
    receipt = export.verify(args.freeze_sha256, args.study_sha256,
                            {"replay": args.replay_python, "audit": args.audit_python})
    assert str(Path(__file__).resolve().relative_to(export.OWNER)) in receipt["files_sha256"]
    print(json.dumps(receipt, sort_keys=True, indent=2))
