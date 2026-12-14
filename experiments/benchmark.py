"""Compara o tempo do passo em laço (versão antiga) com o passo vetorizado."""
import time

import numpy as np

import comum
from model import criar_grade, proximo_passo
from legado import proximo_passo_laco


def cronometrar(fn, repeticoes):
    t0 = time.perf_counter()
    for _ in range(repeticoes):
        fn()
    return (time.perf_counter() - t0) / repeticoes


def main():
    rng = np.random.default_rng(0)
    linhas = ["n,segundos_laco,segundos_vetorizado,aceleracao"]
    for n in (100, 200, 400):
        grade = criar_grade(n, 0.6, rng)
        grade[rng.random(grade.shape) < 0.03] = 2
        r = rng.random(grade.shape)
        t_laco = cronometrar(lambda: proximo_passo_laco(grade, 0.05, 0.001, r), 3)
        t_vet = cronometrar(lambda: proximo_passo(grade, 0.05, 0.001, periodica=False, sorteio=r), 50)
        linhas.append(f"{n},{t_laco:.5f},{t_vet:.6f},{t_laco / t_vet:.0f}")
        print(linhas[-1])
    (comum.RESULTADOS / "benchmark.csv").write_text("\n".join(linhas) + "\n")


if __name__ == "__main__":
    main()
