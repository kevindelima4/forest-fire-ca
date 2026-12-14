"""Fig. 1. Instantâneos do autômato passo a passo (grade 200 x 200, bordas periódicas).

p = 0,05 e f = 0,0005 (f/p = 1/100). Verde = árvore, vermelho = fogo, bege = vazia.
"""
import numpy as np

import comum
from comum import plt
from model import criar_grade, proximo_passo
from matplotlib.patches import Patch

N, P, F = 200, 0.05, 0.0005
INSTANTES = [0, 50, 150, 300, 600]


def main():
    rng = np.random.default_rng(10)
    grade = criar_grade(N, 0.6, rng)
    fotos = {}
    for t in range(INSTANTES[-1] + 1):
        if t in INSTANTES:
            fotos[t] = grade.copy()
        grade = proximo_passo(grade, P, F, rng)
    fig, eixos = plt.subplots(1, len(INSTANTES), figsize=(7.2, 1.85))
    for ax, t in zip(eixos, INSTANTES):
        ax.imshow(fotos[t], cmap=comum.CMAP_ESTADOS, vmin=0, vmax=2, interpolation="nearest")
        ax.set_title(f"t = {t}", fontsize=8)
        ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    fig.legend(handles=[Patch(color=c, label=l) for c, l in zip(comum.CMAP_ESTADOS.colors, ("vazia", "árvore", "em chamas"))],
               loc="lower center", ncol=3, fontsize=7, bbox_to_anchor=(0.5, -0.06))
    fig.tight_layout()
    fig.savefig(comum.FIGURAS / "fig1_instantaneos.png")


if __name__ == "__main__":
    main()
