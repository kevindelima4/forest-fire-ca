"""E3. Geometria da área queimada: dimensão de box-counting dos maiores incêndios.

Grade 512 x 512, bordas periódicas, p = 0,05, f/p = 1/1000. Uma rodada com
vizinhança de von Neumann e outra com Moore. Guarda a cicatriz dos 10 maiores
incêndios de cada rodada e mede a dimensão com caixas de 1 a 128 (ajuste de 2 a 64).
Saídas: results/e3_dimensoes.csv, results/e3_cicatriz_*.npy e a Fig. 4.
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import comum
from comum import plt
from model import criar_grade, passo_instantaneo
from fractal import dimensao_box_counting

N, P, THETA, AQUECIMENTO, PASSOS, TOP = 512, 0.05, 1000, 2000, 8000, 10


def rodar(vizinhanca):
    rng = np.random.default_rng([3, len(vizinhanca)])
    grade = criar_grade(N, 0.4, rng)
    f = P / THETA
    for _ in range(AQUECIMENTO):
        passo_instantaneo(grade, P, f, rng, vizinhanca=vizinhanca)
    maiores = []          # (tamanho, cicatriz)
    densidade = []
    for _ in range(PASSOS):
        tamanhos, cicatrizes = passo_instantaneo(grade, P, f, rng, vizinhanca=vizinhanca, guardar_cicatrizes=True)
        densidade.append((grade == 1).mean())
        for s, c in zip(tamanhos, cicatrizes):
            if len(maiores) < TOP or s > maiores[-1][0]:
                maiores.append((s, c))
                maiores.sort(key=lambda x: -x[0])
                del maiores[TOP:]
    return vizinhanca, maiores, float(np.mean(densidade))


def main():
    with ProcessPoolExecutor() as ex:
        saidas = list(ex.map(rodar, ["von_neumann", "moore"]))
    linhas = ["vizinhanca,densidade_media,posicao,tamanho,dimensao"]
    resumo = {}
    for viz, maiores, dens in saidas:
        dims = []
        for k, (s, c) in enumerate(maiores):
            d, e, nc = dimensao_box_counting(c)
            dims.append(d)
            linhas.append(f"{viz},{dens:.4f},{k + 1},{s},{d:.3f}")
        resumo[viz] = (np.mean(dims), np.std(dims, ddof=1), maiores[0][1], dens)
        np.save(comum.RESULTADOS / f"e3_cicatriz_{viz}.npy", maiores[0][1])
        linhas.append(f"{viz},{dens:.4f},media,,{np.mean(dims):.3f}")
        linhas.append(f"{viz},{dens:.4f},desvio,,{np.std(dims, ddof=1):.3f}")
    (comum.RESULTADOS / "e3_dimensoes.csv").write_text("\n".join(linhas) + "\n")
    print("\n".join(linhas))

    fig, eixos = plt.subplots(1, 3, figsize=(7.2, 2.6), gridspec_kw={"width_ratios": [1, 1, 1.15]})
    nomes = {"von_neumann": "von Neumann", "moore": "Moore"}
    for ax, viz, letra in zip(eixos[:2], ("von_neumann", "moore"), "ab"):
        cic = resumo[viz][2]
        ax.imshow(cic, cmap=comum.ListedColormap(["#efe6d2", "#3a2a1a"]), interpolation="nearest")
        ax.set_title(f"{letra}  Maior cicatriz, {nomes[viz]}\n({comum.numero_br(int(cic.sum()))} árvores)", fontsize=8, loc="left")
        ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(True)
    ax = eixos[2]
    for cor, viz in zip(comum.CAT, ("von_neumann", "moore")):
        d, e, nc = dimensao_box_counting(resumo[viz][2])
        ax.loglog(e, nc, "o-", ms=4, lw=1.2, color=cor, label=f"{nomes[viz]}: D = {comum.numero_br(resumo[viz][0], 2)} ± {comum.numero_br(resumo[viz][1], 2)}")
    ax.set(xlabel="lado da caixa ε (células)", ylabel="caixas ocupadas N(ε)")
    ax.set_title("c  Contagem de caixas", fontsize=8, loc="left")
    ax.legend(fontsize=6.5, loc="lower left")
    fig.tight_layout()
    fig.savefig(comum.FIGURAS / "fig4_fractal.png")


if __name__ == "__main__":
    main()
