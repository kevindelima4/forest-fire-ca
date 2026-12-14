"""E4. Política de supressão de focos.

Grade 256 x 256, bordas periódicas, von Neumann, p = 0,05, f/p = 1/1000.
q = probabilidade de apagar um foco antes de ele se espalhar, em
0; 0,25; 0,5; 0,75; 0,9. Duas políticas:

* "todos": qualquer foco pode ser apagado. No modelo de queima instantânea,
  isso equivale a trocar f por f(1 - q) (um raio apagado é igual a um raio
  que não caiu), e o experimento confere isso.
* "so_pequenos": só dá para apagar o foco se o aglomerado tiver até
  LIMITE árvores; incêndios que seriam grandes escapam (a política de
  "apagar todo foco pequeno").

3 sementes, 1.000 passos descartados e 8.000 registrados por configuração.
Saídas: results/e4_supressao.csv e a Fig. 5.
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import comum
from comum import plt
from model import criar_grade, passo_instantaneo

N, P, THETA, AQUECIMENTO, PASSOS = 256, 0.05, 1000, 1000, 8000
QS = [0.0, 0.25, 0.5, 0.75, 0.9]
POLITICAS = {"todos": None, "so_pequenos": 100}
LIMITE = POLITICAS["so_pequenos"]
SEMENTES = range(3)
GRANDE = 0.05 * N * N     # "incêndio grande": queima mais de 5% da grade


def rodar(args):
    politica, q, semente = args
    rng = np.random.default_rng([4, int(q * 100), semente, politica == "todos"])
    grade = criar_grade(N, 0.4, rng)
    f = P / THETA
    opc = dict(q=q, limite_supressao=POLITICAS[politica])
    for _ in range(AQUECIMENTO):
        passo_instantaneo(grade, P, f, rng, **opc)
    tamanhos, dens = [], np.empty(PASSOS)
    for t in range(PASSOS):
        tamanhos += passo_instantaneo(grade, P, f, rng, **opc)
        dens[t] = (grade == 1).mean()
    s = np.asarray(tamanhos)
    return dict(
        politica=politica, q=q, semente=semente,
        densidade=dens.mean(),
        incendios_por_1000_passos=1000 * s.size / PASSOS,
        grandes_por_1000_passos=1000 * (s > GRANDE).sum() / PASSOS,
        top1_media=s[s >= np.percentile(s, 99)].mean(),
        area_queimada_por_passo=s.sum() / PASSOS,
    )


def main():
    tarefas = [(pol, q, s) for pol in POLITICAS for q in QS for s in SEMENTES]
    with ProcessPoolExecutor() as ex:
        saidas = list(ex.map(rodar, tarefas))
    campos = ["densidade", "incendios_por_1000_passos", "grandes_por_1000_passos", "top1_media", "area_queimada_por_passo"]
    linhas = ["politica,q," + ",".join(f"{c},{c}_dp" for c in campos)]
    tabela = {}
    for pol in POLITICAS:
        for q in QS:
            sel = [o for o in saidas if o["politica"] == pol and o["q"] == q]
            vals = {c: (np.mean([o[c] for o in sel]), np.std([o[c] for o in sel], ddof=1)) for c in campos}
            tabela[pol, q] = vals
            linhas.append(f"{pol},{q}," + ",".join(f"{vals[c][0]:.4f},{vals[c][1]:.4f}" for c in campos))
    (comum.RESULTADOS / "e4_supressao.csv").write_text("\n".join(linhas) + "\n")
    print("\n".join(linhas))

    fig, eixos = plt.subplots(1, 3, figsize=(7.2, 2.5))
    titulos = [("densidade", "a  Densidade de árvores", "densidade média"),
               ("grandes_por_1000_passos", "b  Incêndios grandes (> 5% da grade)", "por 1.000 passos"),
               ("top1_media", "c  Tamanho médio do 1% maior", "árvores queimadas")]
    nomes = {"todos": "apagar qualquer foco", "so_pequenos": f"apagar só focos de até {LIMITE} árvores"}
    for ax, (campo, titulo, rotulo) in zip(eixos, titulos):
        for cor, pol in zip(comum.CAT, POLITICAS):
            m = [tabela[pol, q][campo][0] for q in QS]
            d = [tabela[pol, q][campo][1] for q in QS]
            ax.errorbar(range(len(QS)), m, yerr=d, fmt="o-", ms=4.5, lw=1.4, capsize=2, color=cor, label=nomes[pol])
        ax.set_title(titulo, fontsize=8, loc="left")
        ax.set(xlabel="taxa de supressão q", ylabel=rotulo)
        ax.set_xticks(range(len(QS)), ["0", "0,25", "0,5", "0,75", "0,9"])
        comum.eixos_br(ax)
    alcas, rotulos = eixos[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.legend(alcas, rotulos, loc="upper center", ncol=2, fontsize=7.5)
    fig.savefig(comum.FIGURAS / "fig5_supressao.png")


if __name__ == "__main__":
    main()
