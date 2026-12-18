"""Desenha o diagrama de camadas (arquitetura.png)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comum"))
from estilo import AZUL, CINZA, LARANJA, TEXTO, TEXTO_2, VERDE, plt  # noqa: E402

AQUI = Path(__file__).parent
caixas = [
    ("Pessoa pergunta", "“Quanto vendemos\nno Site em novembro?”", CINZA),
    ("Assistente de IA", "escreve o SQL,\nmas não acessa o banco", AZUL),
    ("Camada de segurança", "só SELECT, só views\nliberadas, LIMIT e\ntempo máximo", LARANJA),
    ("Conexão somente leitura", "conta de serviço sem\npermissão de escrita", LARANJA),
    ("Dados", "views só com colunas\nseguras (sem nome,\nCPF, e-mail)", VERDE),
]
fig = plt.figure(figsize=(11, 3.4), dpi=160)
ax = fig.add_axes([0, 0, 1, 0.8])
ax.set_xlim(0, 11)
ax.set_ylim(0, 2.72)
ax.set_aspect("auto")
ax.axis("off")
fig.text(0.012, 0.95, "Como a IA consulta dados da empresa sem pôr nada em risco", fontsize=13, fontweight="bold", va="top")
fig.text(0.012, 0.86, "Cada camada barra sozinha o que a anterior deixar passar", fontsize=9.5, color=TEXTO_2, va="top")
w, g = 1.82, 0.33
for i, (titulo, texto, cor) in enumerate(caixas):
    x = 0.2 + i * (w + g)
    ax.add_patch(plt.Rectangle((x, 0.35), w, 1.55, facecolor="white", edgecolor=cor, linewidth=2.2, joinstyle="round"))
    ax.add_patch(plt.Rectangle((x, 1.58), w, 0.32, facecolor=cor, edgecolor=cor))
    ax.text(x + w / 2, 1.74, titulo, ha="center", va="center", fontsize=8.6, fontweight="bold", color="white")
    ax.text(x + w / 2, 0.95, texto, ha="center", va="center", fontsize=8.3, color=TEXTO)
    if i < len(caixas) - 1:
        ax.annotate("", xy=(x + w + g - 0.03, 1.13), xytext=(x + w + 0.03, 1.13),
                    arrowprops=dict(arrowstyle="-|>", color=TEXTO_2, linewidth=1.4))
fig.savefig(AQUI / "arquitetura.png", facecolor="white")
print("arquitetura.png")
