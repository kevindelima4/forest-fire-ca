"""Caminhos e estilo comuns aos experimentos."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
FIGURAS = RAIZ / "figures"
RESULTADOS = RAIZ / "results"
FIGURAS.mkdir(exist_ok=True)
RESULTADOS.mkdir(exist_ok=True)

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

# cores dos estados da grade: vazia, árvore, fogo
CMAP_ESTADOS = ListedColormap(["#efe6d2", "#2e7d32", "#e8461e"])
# série categórica (azul, laranja, aqua) e rampa sequencial azul (claro -> escuro)
CAT = ["#257de0", "#f47230", "#00b894"]
SEQ = ["#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]

plt.rcParams.update({
    "font.size": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#c2c2c2",
    "axes.grid": True,
    "grid.color": "#e7e7e7",
    "grid.linewidth": 0.6,
    "lines.linewidth": 1.6,
    "legend.frameon": False,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})


def numero_br(x, casas=None):
    """Número no formato brasileiro: vírgula decimal e ponto de milhar."""
    if casas is not None:
        s = f"{x:,.{casas}f}"
    elif abs(x) >= 1000 and float(x).is_integer():
        s = f"{x:,.0f}"
    else:
        s = f"{x:g}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def eixos_br(ax, x=False, y=True):
    """Troca o ponto decimal por vírgula nos rótulos dos eixos lineares."""
    from matplotlib.ticker import FuncFormatter

    fmt = FuncFormatter(lambda v, _: numero_br(round(v, 6)))
    if y:
        ax.yaxis.set_major_formatter(fmt)
    if x:
        ax.xaxis.set_major_formatter(fmt)
