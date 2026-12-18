"""Estilo visual compartilhado pelos gráficos do portfólio."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

AZUL, LARANJA, VERDE = "#257de0", "#f47230", "#00b894"
TEXTO, TEXTO_2, GRADE, CINZA = "#191919", "#666666", "#e6e6e6", "#b8bcc4"

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRADE, "axes.labelcolor": TEXTO_2,
    "xtick.color": TEXTO_2, "ytick.color": TEXTO_2, "text.color": TEXTO,
})


def brl(v, casas=0):
    return "R$ " + f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v, casas=0):
    return f"{v * 100:.{casas}f}".replace(".", ",") + "%"


def cabecalho(fig, titulo, subtitulo, y=0.96):
    fig.text(0.012, y, titulo, fontsize=13, fontweight="bold", ha="left", va="top")
    fig.text(0.012, y - 0.07, subtitulo, fontsize=9.5, color=TEXTO_2, ha="left", va="top")


def limpar(ax, base=True):
    for lado in ("top", "right", "left") + (() if base else ("bottom",)):
        ax.spines[lado].set_visible(False)
    ax.tick_params(length=0)


def figura(largura=9, altura=4.6):
    return plt.subplots(figsize=(largura, altura), dpi=160)
