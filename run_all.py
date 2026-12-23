"""Runs the whole analysis and writes every table to results/.   Usage: python run_all.py"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
(ROOT / "results").mkdir(exist_ok=True)
for name in ("01_official_accuracy", "02_year_ahead_models", "03_hybrid", "04_figures", "05_tables_from_saved_forecasts"):
    print("running", name, flush=True)
    r = subprocess.run([sys.executable, str(ROOT / "code" / f"{name}.py")], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    (ROOT / "results" / f"log_{name}.txt").write_text(r.stdout.lstrip())
print("done")
