"""Autômato celular de incêndio florestal de Drossel e Schwabl (1992).

Versão 2 do modelo de fev/2026, toda vetorizada com NumPy (sem laço por célula).

Estados das células:
    0 = vazia, 1 = árvore, 2 = em chamas

Dois modos de evolução:

* ``proximo_passo``: o autômato "passo a passo" do trabalho original. O fogo
  anda uma célula por passo. Serve para os instantâneos e para comparar com a
  versão antiga.
* ``passo_instantaneo``: o limite de separação de escalas de Drossel e
  Schwabl. Quando cai um raio numa árvore, todo o aglomerado de árvores
  conectado a ela queima no mesmo passo. Assim cada incêndio tem um tamanho
  bem definido (número de árvores queimadas), que é o que os experimentos
  E2, E3 e E4 medem.

Opções novas: bordas periódicas (toroide) ou fixas, vizinhança de von Neumann
(4) ou de Moore (8) e supressão de focos com probabilidade ``q``.
"""
from __future__ import annotations

import numpy as np

from clusters import rotular

VAZIA, ARVORE, FOGO = 0, 1, 2

VON_NEUMANN = "von_neumann"
MOORE = "moore"

_DESLOCAMENTOS = {
    VON_NEUMANN: [(-1, 0), (1, 0), (0, -1), (0, 1)],
    MOORE: [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)],
}


def criar_grade(n: int, densidade: float = 0.6, rng: np.random.Generator | None = None) -> np.ndarray:
    """Grade n x n com uma fração ``densidade`` de árvores sorteadas ao acaso."""
    rng = np.random.default_rng() if rng is None else rng
    return (rng.random((n, n)) < densidade).astype(np.int8)


def algum_vizinho(mascara: np.ndarray, vizinhanca: str = VON_NEUMANN, periodica: bool = True) -> np.ndarray:
    """Para cada célula, diz se algum vizinho tem ``mascara`` verdadeira.

    Com bordas periódicas usa ``np.roll``; com bordas fixas, as células fora da
    grade contam como falsas (como no modelo antigo).
    """
    deslocs = _DESLOCAMENTOS[vizinhanca]
    if periodica:
        saida = np.zeros_like(mascara, dtype=bool)
        for di, dj in deslocs:
            saida |= np.roll(mascara, (di, dj), axis=(0, 1))
        return saida
    n, m = mascara.shape
    p = np.pad(mascara, 1, constant_values=False)
    saida = np.zeros_like(mascara, dtype=bool)
    for di, dj in deslocs:
        # vizinho em (i - di, j - dj), igual ao que np.roll faria
        saida |= p[1 - di:1 - di + n, 1 - dj:1 - dj + m]
    return saida


def proximo_passo(
    grade: np.ndarray,
    p: float,
    f: float,
    rng: np.random.Generator | None = None,
    vizinhanca: str = VON_NEUMANN,
    periodica: bool = True,
    q: float = 0.0,
    sorteio: np.ndarray | None = None,
) -> np.ndarray:
    """Um passo síncrono do autômato, com as quatro regras do modelo original.

    1. Extinção: célula em chamas vira vazia.
    2. Propagação: árvore com vizinho em chamas pega fogo.
    3. Crescimento: célula vazia vira árvore com probabilidade ``p``.
    4. Raio: árvore sem vizinho em chamas pega fogo com probabilidade ``f``;
       o foco é apagado na hora com probabilidade ``q`` (supressão).

    ``sorteio`` permite passar os números aleatórios prontos (usado no teste que
    compara esta versão com a versão em laço).
    """
    rng = np.random.default_rng() if rng is None else rng
    r = rng.random(grade.shape) if sorteio is None else sorteio
    fogo = grade == FOGO
    arvore = grade == ARVORE
    vazia = grade == VAZIA
    vizinho_em_chamas = algum_vizinho(fogo, vizinhanca, periodica)

    nova = grade.copy()
    nova[fogo] = VAZIA
    nova[arvore & vizinho_em_chamas] = FOGO
    nova[vazia & (r < p)] = ARVORE
    raio = arvore & ~vizinho_em_chamas & (r < f)
    if q > 0:
        raio &= rng.random(grade.shape) >= q
    nova[raio] = FOGO
    return nova


def executar_simulacao(grade, passos, p, f, rng=None, **opcoes):
    """Roda ``passos`` passos do modo passo a passo.

    Devolve a grade final e um array (passos + 1) x 3 com a fração de células
    vazias, com árvore e em chamas em cada instante.
    """
    rng = np.random.default_rng() if rng is None else rng
    fracoes = np.empty((passos + 1, 3))
    total = grade.size
    for t in range(passos + 1):
        fracoes[t] = np.bincount(grade.ravel(), minlength=3)[:3] / total
        if t < passos:
            grade = proximo_passo(grade, p, f, rng, **opcoes)
    return grade, fracoes


def passo_instantaneo(
    grade: np.ndarray,
    p: float,
    f: float,
    rng: np.random.Generator,
    vizinhanca: str = VON_NEUMANN,
    periodica: bool = True,
    q: float = 0.0,
    limite_supressao: int | None = None,
    guardar_cicatrizes: bool = False,
):
    """Um passo do modo de queima instantânea.

    Ordem: árvores crescem (prob. ``p`` em cada vazia), raios caem (prob. ``f``
    em cada árvore) e cada aglomerado atingido queima inteiro de uma vez.

    Supressão: cada raio é apagado com probabilidade ``q`` antes de se
    espalhar. Se ``limite_supressao`` for dado, só dá para apagar incêndios
    pequenos: o foco só pode ser apagado se o aglomerado tiver até esse número
    de árvores (a política "apagar todo foco pequeno").

    Devolve a lista de tamanhos dos incêndios do passo e, se pedido, a máscara
    de cada incêndio (a cicatriz da área queimada).
    """
    vazia = grade == VAZIA
    grade[vazia & (rng.random(grade.shape) < p)] = ARVORE
    arvore = grade == ARVORE
    raios = np.flatnonzero(arvore.ravel() & (rng.random(grade.size) < f))
    if raios.size == 0:
        return ([], []) if guardar_cicatrizes else []

    rotulos, _ = rotular(arvore, vizinhanca, periodica)
    rot_plano = rotulos.ravel()
    tamanhos = np.bincount(rot_plano)
    rot_raios = rot_plano[raios]

    if q > 0:
        apagado = rng.random(raios.size) < q
        if limite_supressao is not None:
            apagado &= tamanhos[rot_raios] <= limite_supressao
        rot_raios = rot_raios[~apagado]

    queimam = np.unique(rot_raios)
    if queimam.size == 0:
        return ([], []) if guardar_cicatrizes else []

    marca = np.zeros(tamanhos.size, dtype=bool)
    marca[queimam] = True
    queimadas = marca[rotulos]
    grade[queimadas] = VAZIA
    incendios = tamanhos[queimam].tolist()
    if not guardar_cicatrizes:
        return incendios
    cicatrizes = [rotulos == r for r in queimam]
    return incendios, cicatrizes
