"""Dimensão fractal por contagem de caixas (box-counting)."""
from __future__ import annotations

import numpy as np


def contar_caixas(mascara: np.ndarray, tamanhos=(1, 2, 4, 8, 16, 32, 64, 128)):
    """Número de caixas de lado e que contêm ao menos uma célula da máscara.

    A grade deve ter lado divisível por cada tamanho de caixa. Como as caixas
    ladrilham a grade inteira, a contagem também vale para a grade periódica.
    """
    n = mascara.shape[0]
    contagens = []
    for e in tamanhos:
        if n % e:
            raise ValueError(f"lado {n} não é divisível pela caixa {e}")
        blocos = mascara.reshape(n // e, e, n // e, e).any(axis=(1, 3))
        contagens.append(int(blocos.sum()))
    return np.asarray(tamanhos), np.asarray(contagens)


def dimensao_box_counting(mascara, tamanhos=(1, 2, 4, 8, 16, 32, 64, 128), faixa=(2, 64)):
    """Estima a dimensão pela inclinação de log N(e) contra log(1/e).

    Só usa as caixas dentro de ``faixa`` (as menores saturam no tamanho de
    uma célula e as maiores no tamanho da grade).
    """
    e, nc = contar_caixas(mascara, tamanhos)
    sel = (e >= faixa[0]) & (e <= faixa[1]) & (nc > 0)
    inclinacao, intercepto = np.polyfit(np.log(1 / e[sel]), np.log(nc[sel]), 1)
    return inclinacao, e, nc
