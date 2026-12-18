"""Funil por etapa, conversão por origem do lead, atingimento de meta e comissão por faixas.

Faixas de comissão (sobre o valor vendido no mês), definidas em FAIXAS:
  < 70% da meta -> 0% | 70% a 99% -> 1% | 100% a 119% -> 2% | >= 120% -> 3%
Saída: funil.png, atingimento_meta.png, comissoes_2026.csv, resumo.md
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comum"))
from estilo import AZUL, CINZA, LARANJA, VERDE, brl, cabecalho, figura, limpar, pct  # noqa: E402

AQUI = Path(__file__).parent
ORDEM = ["Lead", "Oportunidade", "Proposta", "Fechado"]
FAIXAS = [(0.0, 0.0), (0.70, 0.01), (1.00, 0.02), (1.20, 0.03)]     # (atingimento mínimo, alíquota)


def aliquota(atingimento):
    taxa = 0.0
    for minimo, t in FAIXAS:
        if atingimento >= minimo:
            taxa = t
    return taxa


def comissoes(df, metas):
    fech = df[df["etapa_atual"] == "Fechado"].copy()
    fech["mes"] = pd.to_datetime(fech["fechado_em"]).dt.to_period("M").astype(str)
    vendido = fech.groupby(["vendedor", "mes"])["valor"].sum()
    # inclui os meses SEM nenhuma venda (vendido = 0), senão a média de atingimento fica inflada
    grade = pd.MultiIndex.from_product([metas["vendedor"], [f"2026-{m:02d}" for m in range(1, 13)]], names=["vendedor", "mes"])
    mensal = vendido.reindex(grade, fill_value=0).reset_index(name="vendido")
    mensal = mensal.merge(metas, on="vendedor")
    mensal["atingimento"] = mensal["vendido"] / mensal["meta_mensal"]
    mensal["aliquota"] = mensal["atingimento"].map(aliquota)
    mensal["comissao"] = (mensal["vendido"] * mensal["aliquota"]).round(2)
    return mensal


def main():
    df = pd.read_csv(AQUI / "oportunidades.csv")
    metas = pd.read_csv(AQUI / "metas.csv")
    # ---- funil acumulado: quem chegou ao menos até cada etapa
    nivel = df["etapa_atual"].map({e: i for i, e in enumerate(ORDEM)})
    chegaram = [int((nivel >= i).sum()) for i in range(len(ORDEM))]
    fig, ax = figura(8.5, 4.2)
    fig.subplots_adjust(top=0.78, left=0.17, right=0.95, bottom=0.07)
    ax.barh(ORDEM[::-1], chegaram[::-1], color=[VERDE, AZUL, AZUL, AZUL], height=0.62)
    for y, (v, i) in enumerate(zip(chegaram[::-1], range(len(ORDEM) - 1, -1, -1))):
        extra = "" if i == 0 else f"  ({pct(chegaram[i] / chegaram[i - 1], 0)} da etapa anterior)"
        ax.text(v + chegaram[0] * 0.01, y, f"{v:,}".replace(",", ".") + extra, va="center", fontsize=9.5)
    ax.set_xlim(0, chegaram[0] * 1.45)
    ax.set_xticks([])
    limpar(ax, base=False)
    cabecalho(fig, "Funil comercial 2026: onde os negócios se perdem",
              f"De {chegaram[0]:,} leads, {chegaram[-1]} viraram venda ({pct(chegaram[-1] / chegaram[0], 1)}).".replace(",", "."))
    fig.savefig(AQUI / "funil.png", facecolor="white")

    # ---- conversão por origem (lead -> fechado)
    por_origem = df.groupby("origem").agg(leads=("id", "size"), fechados=("etapa_atual", lambda s: (s == "Fechado").sum()))
    por_origem["conv"] = por_origem["fechados"] / por_origem["leads"]
    por_origem = por_origem.sort_values("conv", ascending=False)

    # ---- comissão
    mensal = comissoes(df, metas)
    mensal.to_csv(AQUI / "comissoes_2026.csv", index=False)
    resumo = mensal.groupby("vendedor").agg(vendido=("vendido", "sum"), comissao=("comissao", "sum"),
                                            meses_na_meta=("atingimento", lambda s: (s >= 1).sum()),
                                            atingimento_medio=("atingimento", "mean")).sort_values("vendido")
    fig, ax = figura(8.5, 4.6)
    fig.subplots_adjust(top=0.78, left=0.1, right=0.95, bottom=0.07)
    cores = [VERDE if a >= 1 else (AZUL if a >= 0.7 else LARANJA) for a in resumo["atingimento_medio"]]
    ax.barh(resumo.index, resumo["atingimento_medio"], color=cores, height=0.6)
    ax.axvline(1, color="#191919", linewidth=1, linestyle=(0, (4, 3)))
    ax.text(1.01, len(resumo) - 0.4, "meta", fontsize=9)
    for y, a in enumerate(resumo["atingimento_medio"]):
        ax.text(a + 0.02, y, pct(a), va="center", fontsize=9.5)
    ax.set_xlim(0, resumo["atingimento_medio"].max() * 1.2)
    ax.set_xticks([])
    limpar(ax, base=False)
    cabecalho(fig, "Atingimento médio da meta mensal, por vendedor",
              "Verde: bateu a meta. Azul: entre 70% e 100%. Laranja: abaixo de 70% (sem comissão).")
    fig.savefig(AQUI / "atingimento_meta.png", facecolor="white")

    with open(AQUI / "resumo.md", "w", encoding="utf-8") as f:
        f.write("# Resumo (gerado por funil_e_comissao.py)\n\n")
        f.write(f"- Leads: **{chegaram[0]}** | Oportunidades: **{chegaram[1]}** | Propostas: **{chegaram[2]}** | Fechados: **{chegaram[3]}**\n")
        f.write(f"- Total vendido: **{brl(mensal['vendido'].sum())}** | Comissão total: **{brl(mensal['comissao'].sum())}** "
                f"({pct(mensal['comissao'].sum() / mensal['vendido'].sum(), 2)} do vendido)\n\n")
        f.write("## Conversão lead -> venda por origem\n\n| origem | leads | fechados | conversão |\n|---|---|---|---|\n")
        for o, r in por_origem.iterrows():
            f.write(f"| {o} | {int(r.leads)} | {int(r.fechados)} | {pct(r.conv, 1)} |\n")
        f.write("\n## Por vendedor\n\n| vendedor | vendido | comissão | meses na meta | atingimento médio |\n|---|---|---|---|---|\n")
        for v, r in resumo.sort_values("vendido", ascending=False).iterrows():
            f.write(f"| {v} | {brl(r.vendido)} | {brl(r.comissao)} | {int(r.meses_na_meta)} | {pct(r.atingimento_medio)} |\n")
    print(f"funil {chegaram}; vendido {brl(mensal['vendido'].sum())}; comissão {brl(mensal['comissao'].sum())}")


if __name__ == "__main__":
    main()
