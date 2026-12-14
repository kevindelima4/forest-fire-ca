"""Testes de conferência. Rode com:  python tests/test_modelo.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from model import criar_grade, proximo_passo, passo_instantaneo, algum_vizinho  # noqa: E402
from clusters import rotular  # noqa: E402
from fractal import dimensao_box_counting  # noqa: E402
from legado import proximo_passo_laco  # noqa: E402


def test_vetorizado_igual_ao_laco():
    """Com os mesmos números aleatórios, a versão nova repete a antiga célula a célula."""
    rng = np.random.default_rng(1)
    grade = criar_grade(60, 0.6, rng)
    grade[rng.random(grade.shape) < 0.05] = 2
    for _ in range(40):
        r = rng.random(grade.shape)
        antiga = proximo_passo_laco(grade, 0.05, 0.01, r)
        nova = proximo_passo(grade, 0.05, 0.01, periodica=False, sorteio=r)
        assert np.array_equal(antiga, nova)
        grade = nova


def test_bordas_periodicas():
    m = np.zeros((5, 5), bool)
    m[0, 2] = True
    v = algum_vizinho(m, periodica=True)
    assert v[4, 2] and v[1, 2] and v[0, 1] and v[0, 3]
    assert not algum_vizinho(m, periodica=False)[4, 2]


def test_rotulos_atravessam_a_borda():
    m = np.zeros((6, 6), bool)
    m[2, 0] = m[2, 5] = True          # vizinhos pela borda esquerda/direita
    m[0, 3] = m[5, 3] = True          # vizinhos pela borda de cima/baixo
    m[0, 0] = m[5, 5] = False
    _, n_fixa = rotular(m, periodica=False)
    _, n_toro = rotular(m, periodica=True)
    assert n_fixa == 4 and n_toro == 2
    d = np.zeros((6, 6), bool)
    d[0, 0] = d[5, 5] = True          # só a diagonal liga os dois
    assert rotular(d, "von_neumann", True)[1] == 2
    assert rotular(d, "moore", True)[1] == 1


def test_queima_instantanea_queima_o_aglomerado_inteiro():
    rng = np.random.default_rng(0)
    grade = np.zeros((32, 32), np.int8)
    grade[10:20, 10:20] = 1
    tamanhos = passo_instantaneo(grade, p=0.0, f=1.0, rng=rng)
    assert tamanhos == [100] and grade.sum() == 0


def test_supressao_total_nao_queima_nada():
    rng = np.random.default_rng(0)
    grade = np.ones((16, 16), np.int8)
    assert passo_instantaneo(grade, 0.0, 1.0, rng, q=1.0) == [] and grade.sum() == 256


def test_box_counting_formas_conhecidas():
    cheio = np.ones((256, 256), bool)
    linha = np.zeros((256, 256), bool)
    linha[100, :] = True
    assert abs(dimensao_box_counting(cheio)[0] - 2) < 1e-9
    assert abs(dimensao_box_counting(linha)[0] - 1) < 1e-9


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_"):
            fn()
            print("ok ", nome)
