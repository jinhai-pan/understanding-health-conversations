"""Run every step in order: python3 run_all.py"""
import subprocess
import sys
from pathlib import Path

for step in sorted(Path(__file__).resolve().parent.glob('step*.py')):
    print(f'\n===== {step.name} =====', flush=True)
    subprocess.run([sys.executable, str(step)], check=True)
print('\nAll steps finished. The results are in the folder "outputs".')
