"""Mede aderência ao SLA e envelhecimento do backlog. Data de corte: 18/12/2026.

Saída: sla_mensal.png, backlog_por_squad.png, resumo_sla.md
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comum"))
from estilo import AZUL, CINZA, LARANJA, TEXTO, TEXTO_2, cabecalho, figura, limpar, pct  # noqa: E402

AQUI = Path(__file__).parent
CORTE = pd.Timestamp("2026-12-18 12:00")
MES_PT = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def carregar():
    df = pd.read_csv(AQUI / "chamados.csv", parse_dates=["criado_em", "resolvido_em"])
    df["horas"] = (df["resolvido_em"].fillna(CORTE) - df["criado_em"]).dt.total_seconds() / 3600
    df["aberto"] = df["resolvido_em"].isna()
    df["estourou"] = df["horas"] > df["sla_horas"]       # aberto há mais que o SLA também conta como estourado
    df["mes"] = df["criado_em"].dt.month
    return df


def grafico_mensal(df):
    m = df.groupby("mes").agg(aderencia=("estourou", lambda s: 1 - s.mean()), n=("estourou", "size"))
    fig, ax = figura(9, 4.6)
    fig.subplots_adjust(top=0.78, left=0.08, right=0.97, bottom=0.12)
    x = list(range(len(m)))
    ax.plot(x, m["aderencia"], color=AZUL, linewidth=2, marker="o", markersize=5.5,
            markerfacecolor=AZUL, markeredgecolor="white", markeredgewidth=1.5)
    ax.axvline(7.5, color=LARANJA, linewidth=1.2, linestyle=(0, (4, 3)))
    ax.text(7.58, 0.99, "Processo novo\n(set/2026)", color=LARANJA, fontsize=9, va="top")
    ax.set_xticks(x, [MES_PT[i - 1] for i in m.index])
    ax.set_ylim(0, 1.02)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}%")
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)
    for i in (0, 6, len(m) - 1):
        ax.annotate(pct(m["aderencia"].iloc[i]), (i, m["aderencia"].iloc[i]), textcoords="offset points",
                    xytext=(0, -16), ha="center", fontsize=9)
    limpar(ax)
    antes = 1 - df[df["mes"] <= 8]["estourou"].mean()
    depois = 1 - df[df["mes"] >= 9]["estourou"].mean()
    cabecalho(fig, "Aderência ao SLA por mês de abertura do chamado",
              f"Média antes do processo novo: {pct(antes)}. Depois: {pct(depois)}.")
    fig.savefig(AQUI / "sla_mensal.png", facecolor="white")
    return antes, depois


def grafico_backlog(df):
    ab = df[df["aberto"]].copy()
    ab["situacao"] = ab["estourou"].map({True: "Fora do SLA", False: "Dentro do SLA"})
    t = ab.pivot_table(index="squad", columns="situacao", values="chamado", aggfunc="count", fill_value=0)
    for c in ("Dentro do SLA", "Fora do SLA"):
        if c not in t:
            t[c] = 0
    t["total"] = t.sum(axis=1)
    t = t.sort_values("total")
    fig, ax = figura(8.5, 3.9)
    fig.subplots_adjust(top=0.76, left=0.14, right=0.95, bottom=0.07)
    ax.barh(t.index, t["Dentro do SLA"], color=AZUL, height=0.6, label="Dentro do SLA")
    ax.barh(t.index, t["Fora do SLA"], left=t["Dentro do SLA"] + 0.15, color=LARANJA, height=0.6, label="Fora do SLA")
    for y, (a, b) in enumerate(zip(t["Dentro do SLA"], t["Fora do SLA"])):
        ax.text(a + b + 0.4, y, f"{a + b}", va="center", fontsize=9.5)
    ax.set_xticks([])
    limpar(ax, base=False)
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    cabecalho(fig, "Backlog aberto hoje, por squad", f"{len(ab)} chamados em aberto; laranja = já estourou o SLA")
    fig.savefig(AQUI / "backlog_por_squad.png", facecolor="white")
    return len(ab), int(ab["estourou"].sum())


def main():
    df = carregar()
    antes, depois = grafico_mensal(df)
    n_ab, n_fora = grafico_backlog(df)
    por_prior = (1 - df.groupby("prioridade")["estourou"].mean()).reindex(["Crítica", "Alta", "Média", "Baixa"])
    por_tipo = (1 - df.groupby("tipo")["estourou"].mean()).sort_values()
    with open(AQUI / "resumo_sla.md", "w", encoding="utf-8") as f:
        f.write("# Resumo (gerado por analise_sla.py)\n\n")
        f.write(f"- Chamados analisados: **{len(df)}**\n- Aderência ao SLA antes do processo novo (jan-ago): **{pct(antes, 1)}**\n")
        f.write(f"- Aderência depois (set-dez): **{pct(depois, 1)}**\n- Backlog aberto: **{n_ab}**, dos quais **{n_fora}** já fora do SLA\n\n")
        f.write("## Aderência por prioridade\n\n| prioridade | aderência |\n|---|---|\n")
        for k, v in por_prior.items():
            f.write(f"| {k} | {pct(v, 1)} |\n")
        f.write("\n## Aderência por tipo de demanda\n\n| tipo | aderência |\n|---|---|\n")
        for k, v in por_tipo.items():
            f.write(f"| {k} | {pct(v, 1)} |\n")
    print(f"antes {pct(antes, 1)} -> depois {pct(depois, 1)}; backlog {n_ab} ({n_fora} fora do SLA)")


if __name__ == "__main__":
    main()
