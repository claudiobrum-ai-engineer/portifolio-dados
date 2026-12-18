"""Duas perguntas de negócio:
 1) Onde o bot já resolve sozinho, e onde ele só atrapalha?  -> taxa de contenção por motivo
 2) Dá para entender o motivo do contato só lendo a mensagem?  -> classificador simples de texto
    (regras por palavra-chave) medido contra o motivo real.

Saída: contencao_por_motivo.png, oportunidades_automacao.png, resultados.md
"""
import sys
import unicodedata
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comum"))
from estilo import AZUL, CINZA, LARANJA, cabecalho, figura, limpar, pct  # noqa: E402

AQUI = Path(__file__).parent
NOMES = {"segunda_via_fatura": "Segunda via de fatura", "status_pedido": "Status do pedido",
         "duvida_fatura": "Dúvida na fatura", "suporte_tecnico": "Suporte técnico", "cancelamento": "Cancelamento",
         "troca_devolucao": "Troca e devolução", "alterar_cadastro": "Alterar cadastro"}
REGRAS = {   # palavra-chave -> motivo (pontua; vence o motivo com mais pontos)
    "segunda_via_fatura": ["segunda via", "2a via", "boleto", "reenviar"],
    "status_pedido": ["pedido", "entrega", "rastreio", "chegou"],
    "duvida_fatura": ["cobranca", "fatura aumentou", "valor diferente", "nao entendi"],
    "suporte_tecnico": ["internet", "nao liga", "erro", "acessar", "problema"],
    "cancelamento": ["cancelar", "encerrar", "cancelamento"],
    "troca_devolucao": ["trocar", "devolver", "devolucao", "troca"],
    "alterar_cadastro": ["endereco", "telefone", "email", "cadastr"],
}


def sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


def classificar(msg):
    t = sem_acento(msg)
    pontos = {m: sum(p in t for p in palavras) for m, palavras in REGRAS.items()}
    melhor = max(pontos, key=pontos.get)
    return melhor if pontos[melhor] > 0 else "nao_identificado"


def main():
    df = pd.read_csv(AQUI / "contatos.csv")
    df["motivo_previsto"] = df["mensagem"].map(classificar)

    por_motivo = df.groupby("motivo_real").agg(contatos=("contato", "size"), contencao=("resolvido_no_bot", "mean"),
                                               csat=("csat", "mean")).reset_index()
    por_motivo["nome"] = por_motivo["motivo_real"].map(NOMES)
    # horas que o time humano gasta nos contatos que o bot NÃO resolveu
    humano = df[df["resolvido_no_bot"] == 0].groupby("motivo_real")["minutos_ate_resolver"].sum() / 60
    por_motivo["horas_humanas"] = por_motivo["motivo_real"].map(humano)

    # gráfico 1: contenção
    d = por_motivo.sort_values("contencao")
    fig, ax = figura(9, 4.6)
    fig.subplots_adjust(top=0.78, left=0.22, right=0.93, bottom=0.07)
    ax.barh(d["nome"], d["contencao"], color=AZUL, height=0.6)
    for y, (c, n) in enumerate(zip(d["contencao"], d["contatos"])):
        ax.text(c + 0.012, y, f"{pct(c)}  ({n:,} contatos)".replace(",", "."), va="center", fontsize=9)
    ax.set_xlim(0, 1.3)
    ax.set_xticks([])
    limpar(ax, base=False)
    cabecalho(fig, "Quanto o bot resolve sozinho, por motivo de contato",
              f"Contenção geral: {pct(df['resolvido_no_bot'].mean())}. Faturas e pedidos já funcionam; o resto vai para gente.")
    fig.savefig(AQUI / "contencao_por_motivo.png", facecolor="white")

    # gráfico 2: onde está o tempo humano (oportunidade)
    o = por_motivo.sort_values("horas_humanas")
    fig, ax = figura(9, 4.6)
    fig.subplots_adjust(top=0.78, left=0.22, right=0.93, bottom=0.07)
    cores = [LARANJA if h == o["horas_humanas"].max() else CINZA for h in o["horas_humanas"]]
    ax.barh(o["nome"], o["horas_humanas"], color=cores, height=0.6)
    for y, h in enumerate(o["horas_humanas"]):
        ax.text(h + o["horas_humanas"].max() * 0.015, y, f"{h:,.0f} h".replace(",", "."), va="center", fontsize=9)
    ax.set_xlim(0, o["horas_humanas"].max() * 1.15)
    ax.set_xticks([])
    limpar(ax, base=False)
    top = o.iloc[-1]
    cabecalho(fig, "Horas de atendimento humano gastas nos contatos que o bot não resolveu",
              f"{top['nome']} é o maior bolso de horas: melhor lugar para investir na próxima automação.")
    fig.savefig(AQUI / "oportunidades_automacao.png", facecolor="white")

    ident = df[df["motivo_previsto"] != "nao_identificado"]
    acerto = (ident["motivo_previsto"] == ident["motivo_real"]).mean()
    cobertura = len(ident) / len(df)
    csat_bot = df[df["resolvido_no_bot"] == 1]["csat"].mean()
    csat_hum = df[df["resolvido_no_bot"] == 0]["csat"].mean()
    with open(AQUI / "resultados.md", "w", encoding="utf-8") as f:
        f.write("# Resultados (gerado por analise.py)\n\n")
        f.write(f"- Contatos analisados: **{len(df):,}**\n".replace(",", "."))
        f.write(f"- Contenção do bot: **{pct(df['resolvido_no_bot'].mean(), 1)}**\n")
        f.write(f"- CSAT médio quando o bot resolve: **{csat_bot:.2f}** | quando vai para humano: **{csat_hum:.2f}**\n")
        f.write(f"- Classificador por palavra-chave: entende **{pct(cobertura, 1)}** das mensagens e acerta **{pct(acerto, 1)}** delas\n\n")
        f.write("## Por motivo\n\n| motivo | contatos | contenção | CSAT | horas humanas |\n|---|---|---|---|---|\n")
        for r in por_motivo.sort_values("horas_humanas", ascending=False).itertuples():
            f.write(f"| {r.nome} | {r.contatos} | {pct(r.contencao, 1)} | {r.csat:.2f} | {r.horas_humanas:.0f} |\n")
    print(f"contenção {pct(df['resolvido_no_bot'].mean(), 1)}; classificador cobre {pct(cobertura, 1)} e acerta {pct(acerto, 1)}")


if __name__ == "__main__":
    main()
