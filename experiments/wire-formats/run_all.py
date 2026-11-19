"""Run every self-test, then every demo, saving each demo's output to results/<script>.txt.

Run:  python run_all.py
"""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = ["rlp.py", "ssz.py", "compare.py", "enr.py", "identifiers.py", "snappy.py"]


def main() -> None:
    (HERE / "results").mkdir(exist_ok=True)
    t0 = time.perf_counter()
    for script in SCRIPTS:
        r = subprocess.run([sys.executable, script, "--selftest"], cwd=HERE, capture_output=True, text=True)
        print(r.stdout.strip() or r.stderr.strip())
        if r.returncode:
            sys.exit(f"self-test failed: {script}")
    for script in SCRIPTS:
        r = subprocess.run([sys.executable, script], cwd=HERE, capture_output=True, text=True, check=True)
        (HERE / "results" / script.replace(".py", ".txt")).write_text(r.stdout, encoding="utf-8")
    print(f"all self-tests passed; demo outputs written to results/ ({time.perf_counter() - t0:.1f} s)")


if __name__ == "__main__":
    main()
