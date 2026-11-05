"""Bounded gitless source replay with a type-compatible denied socket."""

import argparse
from datetime import datetime,timezone
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from common import ROOT,write,sha


def verify():
    commands = [["-m","unittest","discover","-s","tests/unit"], ["scripts/study.py","replay","pilot"], ["scripts/study.py","replay","main"],
                ["scripts/analyze.py","pilot","--check"], ["scripts/analyze.py","main","--check"], ["scripts/export.py","--check"], ["scripts/verify.py"],
                ["-m","coupled_flight","compare","--prediction","examples/prediction.json","--observation","examples/observation.json","--allowed-error-m","0.3"]]
    with tempfile.TemporaryDirectory(prefix="ae06-source-") as temp:
        checkout = Path(temp)/"source"
        checkout.mkdir()
        # Only this spec's bounded runtime/study inputs and outputs; no Git or old audits.
        for folder in ("src","scripts","tests","experiments","examples","model_cards","scenario_library","results","reports"):
            shutil.copytree(ROOT/folder,checkout/folder,ignore=shutil.ignore_patterns("__pycache__","tmp"))
        shutil.copy2(ROOT/"environment.json",checkout/"environment.json")
        shutil.copytree(ROOT/"docs/sources",checkout/"docs/sources")
        deny = Path(temp)/"deny";deny.mkdir()
        (deny/"sitecustomize.py").write_text("import socket\nclass DisabledSocket(socket.socket):\n    def __new__(cls,*a,**k):\n        raise RuntimeError('AE-06 network denied')\nsocket.socket=DisabledSocket\n")
        env = dict(os.environ,PYTHONPATH=str(checkout/"src")+os.pathsep+str(deny),PYTHONDONTWRITEBYTECODE="1")
        probe = subprocess.run([sys.executable,"-c","import socket; socket.socket()"],cwd=checkout,env=env,capture_output=True,text=True)
        assert probe.returncode != 0 and "AE-06 network denied" in probe.stderr
        receipts = []
        for args in commands:
            output = subprocess.run([sys.executable,*args],cwd=checkout,env=env,capture_output=True,text=True,timeout=120)
            receipts.append({"command":[Path(sys.executable).name,*args],"exit_code":output.returncode,"stdout":output.stdout,"stderr":output.stderr})
            if output.returncode: raise ValueError(receipts[-1])
    return {"verified_at":datetime.now(timezone.utc).isoformat(),"source_tree_gitless":True,"network_denial_probe":"PASS","commands":receipts,
            "fresh_installation":False,"external_schema_validator_in_export":False,"temporary_export_removed":True}


if __name__ == "__main__":
    p = argparse.ArgumentParser();p.add_argument("--receipt",default="docs/results/2026/11-05/source-export.json")
    args = p.parse_args();write(args.receipt,verify());print("gitless network-denied source replay PASS")
