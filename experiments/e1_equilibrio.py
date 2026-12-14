"""E1. Equilíbrio dinâmico: densidade de árvores para várias razões f/p.

Roda o autômato passo a passo (o modelo original, agora vetorizado) e o modo
de queima instantânea, com 5 sementes cada, 3.000 passos, descartando os 500
primeiros. Saídas: results/e1_resumo.csv, results/e1_series.npz e a Fig. 2.
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import comum
from comum import plt
from model import criar_grade, executar_simulacao, passo_instantaneo

N, P, PASSOS, DESCARTE = 256, 0.05, 3000, 500
RAZOES = [10, 100, 1000, 10000]          # theta = p/f
SEMENTES = range(5)


def rodar(args):
    modo, theta, semente = args
    rng = np.random.default_rng([1, theta, semente])
    grade = criar_grade(N, 0.6, rng)
    f = P / theta
    if modo == "passo":
        _, fr = executar_simulacao(grade, PASSOS, P, f, rng)
        return modo, theta, semente, fr[:, 1]
    dens = np.empty(PASSOS + 1)
    dens[0] = grade.mean()
    for t in range(1, PASSOS + 1):
        passo_instantaneo(grade, P, f, rng)
        dens[t] = (grade == 1).mean()
    return modo, theta, semente, dens


def main():
    tarefas = [(m, th, s) for m in ("passo", "instantaneo") for th in RAZOES for s in SEMENTES]
    with ProcessPoolExecutor() as ex:
        saidas = list(ex.map(rodar, tarefas))
    series = {f"{m}_{th}_{s}": d for m, th, s, d in saidas}
    np.savez_compressed(comum.RESULTADOS / "e1_series.npz", **series)

    linhas = ["modo,f_sobre_p,densidade_media,desvio_entre_sementes,desvio_temporal_medio"]
    resumo = {}
    for m in ("passo", "instantaneo"):
        for th in RAZOES:
            d = np.array([series[f"{m}_{th}_{s}"][DESCARTE:] for s in SEMENTES])
            medias = d.mean(axis=1)
            resumo[m, th] = (medias.mean(), medias.std(ddof=1))
            linhas.append(f"{m},1/{th},{medias.mean():.4f},{medias.std(ddof=1):.4f},{d.std(axis=1).mean():.4f}")
    (comum.RESULTADOS / "e1_resumo.csv").write_text("\n".join(linhas) + "\n")
    print("\n".join(linhas))

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.8), gridspec_kw={"width_ratios": [1.6, 1]})
    t = np.arange(PASSOS + 1)
    for cor, th in zip(comum.SEQ, RAZOES):
        a1.plot(t, series[f"passo_{th}_0"], color=cor, lw=1.0, label=f"f/p = 1/{th}")
    a1.axvline(DESCARTE, color="#8a8a8a", lw=0.8, ls="--")
    a1.set(xlabel="passo de tempo", ylabel="densidade de árvores", title="a  Autômato passo a passo (semente 0)")
    a1.title.set_ha("left"); a1.title.set_x(0)
    a1.legend(fontsize=7, ncol=2, loc="upper right")
    x = np.arange(len(RAZOES))
    for k, (m, nome) in enumerate((("passo", "passo a passo"), ("instantaneo", "queima instantânea"))):
        med = [resumo[m, th][0] for th in RAZOES]
        dp = [resumo[m, th][1] for th in RAZOES]
        a2.errorbar(x + (k - 0.5) * 0.15, med, yerr=dp, fmt="o", ms=5, color=comum.CAT[k], capsize=2, label=nome)
    a2.set_xticks(x, [f"1/{th}" for th in RAZOES])
    a2.set(xlabel="f/p", ylabel="densidade média", title="b  Média de 5 sementes")
    a2.title.set_ha("left"); a2.title.set_x(0)
    a2.legend(fontsize=7)
    comum.eixos_br(a1); comum.eixos_br(a2)
    fig.tight_layout()
    fig.savefig(comum.FIGURAS / "fig2_equilibrio.png")


if __name__ == "__main__":
    main()
