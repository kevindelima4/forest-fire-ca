"""Versão em laço do passo, reconstruída a partir da descrição do artigo de fev/2026.

Serve só de referência: para medir o ganho de velocidade e para testar que a
versão vetorizada dá exatamente o mesmo resultado. Bordas fixas e vizinhança
de von Neumann, como no modelo antigo.
"""
import numpy as np

VAZIA, ARVORE, FOGO = 0, 1, 2


def proximo_passo_laco(grade, p, f, sorteio):
    n, m = grade.shape
    nova = np.empty_like(grade)
    for i in range(n):
        for j in range(m):
            estado = grade[i, j]
            if estado == FOGO:
                nova[i, j] = VAZIA
            elif estado == ARVORE:
                vizinho_em_chamas = False
                for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    a, b = i + di, j + dj
                    if 0 <= a < n and 0 <= b < m and grade[a, b] == FOGO:
                        vizinho_em_chamas = True
                        break
                if vizinho_em_chamas or sorteio[i, j] < f:
                    nova[i, j] = FOGO
                else:
                    nova[i, j] = ARVORE
            else:
                nova[i, j] = ARVORE if sorteio[i, j] < p else VAZIA
    return nova
