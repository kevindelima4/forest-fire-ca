"""Reproduz tudo: testes, medição de velocidade, os quatro experimentos e as cinco figuras.

    python run_all.py

Leva cerca de 7 minutos num computador de 4 núcleos.
"""
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
PASSOS = [
    "tests/test_modelo.py",
    "experiments/benchmark.py",
    "experiments/fig1_instantaneos.py",
    "experiments/e1_equilibrio.py",
    "experiments/e2_tamanhos.py",
    "experiments/e3_fractal.py",
    "experiments/e4_supressao.py",
]

for script in PASSOS:
    print(f"\n=== {script} ===", flush=True)
    subprocess.run([sys.executable, str(RAIZ / script)], check=True)
