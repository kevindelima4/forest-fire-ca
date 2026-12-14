"""E2. Distribuição dos tamanhos dos incêndios (modo de queima instantânea).

Grade 512 x 512, bordas periódicas, von Neumann, p = 0,05 e três razões
f/p = 1/250, 1/1000, 1/4000. Descarta 2.000 passos e registra 15.000.
O expoente é estimado por regressão no histograma log-log (caixas
logarítmicas) na faixa intermediária 10 <= s <= 1000, longe do corte de
tamanho finito. Saídas: results/e2_tamanhos.npz, results/e2_expoentes.csv e a Fig. 3.
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import comum
from comum import plt
from model import criar_grade, passo_instantaneo

N, P, AQUECIMENTO, PASSOS = 512, 0.05, 2000, 15000
RAZOES = [250, 1000, 4000]
FAIXA_AJUSTE = (10, 1000)


def rodar(theta):
    rng = np.random.default_rng([2, theta])
    grade = criar_grade(N, 0.4, rng)
    f = P / theta
    for _ in range(AQUECIMENTO):
        passo_instantaneo(grade, P, f, rng)
    tamanhos, dens = [], np.empty(PASSOS)
    for t in range(PASSOS):
        tamanhos += passo_instantaneo(grade, P, f, rng)
        dens[t] = (grade == 1).mean()
    return theta, np.asarray(tamanhos, dtype=np.int64), dens.mean()


def histograma_log(s, bins_por_decada=8):
    bordas = np.unique(np.floor(np.logspace(0, np.log10(s.max()) + 0.01, int(np.log10(s.max()) * bins_por_decada) + 2)))
    contagem, bordas = np.histogram(s, bins=bordas)
    largura = np.diff(bordas)
    centro = np.sqrt(bordas[:-1] * np.maximum(bordas[1:] - 1, bordas[:-1]))
    dens = contagem / (largura * s.size)
    ok = contagem > 0
    return centro[ok], dens[ok], contagem[ok]


def ajustar(s):
    x, y, _ = histograma_log(s)
    sel = (x >= FAIXA_AJUSTE[0]) & (x <= FAIXA_AJUSTE[1])
    coef, cov = np.polyfit(np.log10(x[sel]), np.log10(y[sel]), 1, cov=True)
    return -coef[0], np.sqrt(cov[0, 0]), coef[1]


def main():
    with ProcessPoolExecutor() as ex:
        saidas = list(ex.map(rodar, RAZOES))
    np.savez_compressed(comum.RESULTADOS / "e2_tamanhos.npz", **{f"theta_{th}": s for th, s, _ in saidas})
    linhas = ["f_sobre_p,incendios,densidade_media,maior_incendio,expoente_tau,erro_padrao"]
    fig, ax = plt.subplots(figsize=(3.6, 3.0))
    for cor, (th, s, d) in zip(comum.SEQ[1:], saidas):
        tau, erro, b = ajustar(s)
        linhas.append(f"1/{th},{s.size},{d:.4f},{s.max()},{tau:.3f},{erro:.3f}")
        x, y, _ = histograma_log(s)
        ax.loglog(x, y, "o", ms=3.2, color=cor, label=f"f/p = 1/{th}  (τ = {comum.numero_br(tau, 2)})")
        if th == RAZOES[-1]:
            xs = np.array(FAIXA_AJUSTE, float)
            ax.loglog(xs, 10 ** b * xs ** (-tau) * 3, color="#474747", lw=1, ls="--")
            ax.text(xs[1] * 1.3, 10 ** b * xs[1] ** (-tau) * 3, f"s$^{{-{comum.numero_br(tau, 2)}}}$", fontsize=8, color="#474747")
    print("\n".join(linhas))
    (comum.RESULTADOS / "e2_expoentes.csv").write_text("\n".join(linhas) + "\n")
    ax.set(xlabel="tamanho do incêndio s (árvores queimadas)", ylabel="P(s)")
    ax.legend(fontsize=7, loc="lower left")
    ax.grid(True, which="major")
    fig.tight_layout()
    fig.savefig(comum.FIGURAS / "fig3_tamanhos.png")


if __name__ == "__main__":
    main()
