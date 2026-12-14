"""Rotulagem de aglomerados de árvores, com bordas periódicas opcionais."""
from __future__ import annotations

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

_ESTRUTURA = {
    "von_neumann": ndimage.generate_binary_structure(2, 1),
    "moore": ndimage.generate_binary_structure(2, 2),
}


def rotular(mascara: np.ndarray, vizinhanca: str = "von_neumann", periodica: bool = True):
    """Rotula os aglomerados conectados de ``mascara``.

    Devolve (rotulos, quantidade). O rótulo 0 é o fundo. Com bordas periódicas,
    aglomerados que se tocam através das bordas da grade são unidos (a grade é
    um toroide).
    """
    rotulos, n = ndimage.label(mascara, structure=_ESTRUTURA[vizinhanca])
    if not periodica or n == 0:
        return rotulos, n

    deslocs = [0] if vizinhanca == "von_neumann" else [-1, 0, 1]
    pares_a, pares_b = [], []
    for d in deslocs:
        # linha de cima com a linha de baixo, e coluna da esquerda com a da direita
        pares_a += [rotulos[0, :], rotulos[:, 0]]
        pares_b += [np.roll(rotulos[-1, :], d), np.roll(rotulos[:, -1], d)]
    a = np.concatenate(pares_a)
    b = np.concatenate(pares_b)
    ok = (a > 0) & (b > 0) & (a != b)
    if not ok.any():
        return rotulos, n

    grafo = coo_matrix((np.ones(ok.sum()), (a[ok], b[ok])), shape=(n + 1, n + 1))
    _, componente = connected_components(grafo, directed=False)
    # renumera: fundo continua 0, os demais ficam 1..k
    _, novo = np.unique(componente[1:], return_inverse=True)
    mapa = np.concatenate([[0], novo + 1])
    return mapa[rotulos], int(novo.max() + 1)
