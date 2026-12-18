"""Gera capa.png (banner do README principal)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estilo import AZUL, LARANJA, TEXTO, TEXTO_2, VERDE, plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
fig = plt.figure(figsize=(12, 4.2), dpi=160)
fig.patch.set_facecolor("#f4f7fb")
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 12)
ax.set_ylim(0, 4.2)
ax.axis("off")
ax.add_patch(plt.Rectangle((0, 3.95), 12, 0.25, color=AZUL))
ax.add_patch(plt.Rectangle((0, 3.95), 3.2, 0.25, color=LARANJA))
ax.add_patch(plt.Rectangle((3.2, 3.95), 1.4, 0.25, color=VERDE))
ax.text(0.6, 3.3, "Claudio Brum", fontsize=30, fontweight="bold", color=TEXTO, va="center")
ax.text(0.6, 2.72, "Dados, dashboards e IA que resolvem problemas de verdade", fontsize=15.5, color=AZUL, va="center", fontweight="bold")
ax.text(0.6, 2.25, "SQL · Python · Looker Studio · Power BI · BigQuery · Governança de dados · Agentes de IA", fontsize=10.5, color=TEXTO_2, va="center")
chips = ["Planilha e dashboard", "SQL + Python", "Limpeza de dados", "Catálogo de métricas",
         "SLA de demandas", "Atendimento", "Funil e comissão", "IA com dados seguro"]
cores = [AZUL, AZUL, AZUL, VERDE, VERDE, LARANJA, LARANJA, LARANJA]
x, y = 0.6, 1.45
for t, c in zip(chips, cores):
    w = 0.115 * len(t) + 0.5
    if x + w > 11.5:
        x, y = 0.6, y - 0.62
    ax.add_patch(FancyBboxPatch((x, y - 0.22), w, 0.44, boxstyle="round,pad=0.02,rounding_size=0.2", fc="white", ec=c, lw=1.8))
    ax.text(x + w / 2, y, t, ha="center", va="center", fontsize=10, color=TEXTO)
    x += w + 0.22
ax.text(0.6, 0.35, "8 cases com dados fictícios · problemas do dia a dia de empresas de verdade", fontsize=10, color=TEXTO_2, va="center", style="italic")
fig.savefig(RAIZ / "capa.png", facecolor=fig.get_facecolor())
print("capa.png")
