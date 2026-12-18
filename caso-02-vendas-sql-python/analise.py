"""Roda as consultas SQL e gera os gráficos e o resumo em Markdown.

Uso:  python gerar_dados.py && python analise.py
Saída: receita_mensal.png, top_produtos.png, ticket_por_canal.png, resultados.md
"""
import re
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

AQUI = Path(__file__).parent
AZUL, TEXTO, TEXTO_2, GRADE = "#257de0", "#191919", "#666666", "#e6e6e6"
MES_PT = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRADE, "axes.labelcolor": TEXTO_2,
    "xtick.color": TEXTO_2, "ytick.color": TEXTO_2, "text.color": TEXTO,
})


def brl(v, casas=0):
    return "R$ " + f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def carregar_consultas():
    texto = (AQUI / "consultas.sql").read_text(encoding="utf-8")
    blocos = re.split(r"^-- name: (\w+)\s*$", texto, flags=re.M)
    return {blocos[i]: blocos[i + 1] for i in range(1, len(blocos), 2)}


def preparar_eixo(ax, titulo, subtitulo):
    ax.figure.text(0.012, 0.95, titulo, fontsize=13, fontweight="bold", ha="left", va="top")
    ax.figure.text(0.012, 0.885, subtitulo, fontsize=9.5, color=TEXTO_2, ha="left", va="top")
    for lado in ("top", "right", "left"):
        ax.spines[lado].set_visible(False)
    ax.tick_params(length=0)


def grafico_receita(df):
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=160)
    fig.subplots_adjust(top=0.78, left=0.09, right=0.97, bottom=0.12)
    x = range(len(df))
    ax.plot(x, df["receita"], color=AZUL, linewidth=2, marker="o", markersize=5.5,
            markerfacecolor=AZUL, markeredgecolor="white", markeredgewidth=1.5)
    ax.set_xticks(list(x), [MES_PT[int(m[5:]) - 1] for m in df["mes"]])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v / 1000:.0f} mil")
    ax.set_ylim(0, df["receita"].max() * 1.18)
    ax.grid(axis="y", color=GRADE, linewidth=0.8)
    ax.set_axisbelow(True)
    pico = df["receita"].idxmax()
    ax.annotate(f"{brl(df.loc[pico, 'receita'])}\n(pico em {MES_PT[int(df.loc[pico, 'mes'][5:]) - 1]})",
                (pico, df.loc[pico, "receita"]), textcoords="offset points", xytext=(-12, 8),
                ha="right", fontsize=9, color=TEXTO)
    total = df["receita"].sum()
    preparar_eixo(ax, "Receita mensal de vendas entregues, 2026",
                  f"Total do ano: {brl(total)}. Novembro (Black Friday) é o mês mais forte.")
    fig.savefig(AQUI / "receita_mensal.png", facecolor="white")
    plt.close(fig)


def grafico_barras(df, rotulo_col, valor_col, titulo, subtitulo, arquivo, formato):
    d = df.sort_values(valor_col)
    fig, ax = plt.subplots(figsize=(9, 0.46 * len(d) + 1.9), dpi=160)
    topo = 0.80 if len(d) > 5 else 0.74
    fig.subplots_adjust(top=topo, left=0.26, right=0.93, bottom=0.07)
    ax.barh(d[rotulo_col], d[valor_col], color=AZUL, height=0.62)
    ax.set_xlim(0, d[valor_col].max() * 1.18)
    ax.set_xticks([])
    for y, v in enumerate(d[valor_col]):
        ax.text(v + d[valor_col].max() * 0.015, y, formato(v), va="center", fontsize=9, color=TEXTO)
    preparar_eixo(ax, titulo, subtitulo)
    ax.spines["bottom"].set_visible(False)
    fig.savefig(AQUI / arquivo, facecolor="white")
    plt.close(fig)


def tabela_md(df):
    cab = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n"
    linhas = ["| " + " | ".join("—" if pd.isna(v) else str(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return cab + "\n".join(linhas) + "\n"


def main():
    con = sqlite3.connect(AQUI / "vendas.db")
    res = {nome: pd.read_sql_query(sql, con) for nome, sql in carregar_consultas().items()}
    con.close()

    grafico_receita(res["receita_mensal"])
    grafico_barras(res["top_produtos"], "nome", "receita",
                   "Os 10 produtos que mais faturam, 2026",
                   "Receita de pedidos entregues, já descontados os descontos",
                   "top_produtos.png", lambda v: brl(v))
    grafico_barras(res["ticket_por_canal"], "canal", "ticket_medio",
                   "Ticket médio por pedido e canal de venda, 2026",
                   "Valor médio de cada pedido entregue",
                   "ticket_por_canal.png", lambda v: brl(v, 2))

    rec = res["receita_mensal"]
    rc = res["recorrencia"]
    with open(AQUI / "resultados.md", "w", encoding="utf-8") as f:
        f.write("# Resultados (gerado por analise.py)\n\n")
        f.write(f"- Receita total de pedidos entregues: **{brl(rec['receita'].sum())}** em "
                f"{int(rec['pedidos'].sum())} pedidos.\n")
        f.write(f"- Melhor mês: **{rec.loc[rec['receita'].idxmax(), 'mes']}** "
                f"({brl(rec['receita'].max())}).\n")
        recorrentes = rc.loc[rc["faixa"] != "1 pedido", "pct_clientes"].sum()
        f.write(f"- **{recorrentes:.1f}%** dos clientes compraram mais de uma vez.\n\n")
        for nome, df in res.items():
            f.write(f"## {nome}\n\n{tabela_md(df)}\n")
    print("ok:", ", ".join(res), "->", "3 gráficos + resultados.md")


if __name__ == "__main__":
    main()
