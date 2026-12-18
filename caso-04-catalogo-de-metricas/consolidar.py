"""Agrupa pedidos de indicador que são, na prática, a MESMA métrica.

Passos: normaliza o texto (acentos, abreviações, sinônimos do jargão de Compras),
vira um conjunto de palavras-chave e compara por similaridade (Jaccard).
  - similaridade >= 0.75  -> junta automaticamente
  - entre 0.50 e 0.75     -> vai para REVISÃO HUMANA (revisao_humana.csv)
  - abaixo disso          -> métricas diferentes
O script NÃO consulta o gabarito: ele só é usado no teste.

Saída: catalogo_metricas.csv, revisao_humana.csv, relatorio_consolidacao.md,
       antes_depois.png, metricas_mais_pedidas.png
"""
import sys
import unicodedata
from collections import Counter
from itertools import combinations
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comum"))
from estilo import AZUL, CINZA, LARANJA, TEXTO, TEXTO_2, cabecalho, figura, limpar  # noqa: E402

AQUI = Path(__file__).parent
LIMITE_AUTO, LIMITE_REVISAO = 0.75, 0.50

# frases (aplicadas antes de separar em palavras)
FRASES = [("lead time", "prazo medio"), ("ticket medio", "valor medio"), ("nota fiscal", "nf"),
          ("notas fiscais", "nf"), ("sem contrato", "fora contrato"), ("r$", "valor"),
          ("%", " taxa "), ("tempo medio", "prazo medio"), ("top 10", "top 10 "), ("10 maiores", "top 10")]
# palavra -> substituição (pode virar várias palavras)
SINONIMOS = {
    "qtd": "quantidade", "qtde": "quantidade", "numero": "quantidade", "vlr": "valor",
    "perc": "taxa", "pct": "taxa", "percentual": "taxa", "tx": "taxa", "concentracao": "taxa",
    "po": "pedido", "pmp": "prazo medio pagar", "otd": "taxa entrega prazo", "saving": "economia",
    "economizado": "economia", "tempo": "prazo", "media": "medio", "vigente": "ativo",
    "compra": "pedido", "comprado": "pedido", "fornec": "fornecedor", "maior": "top",
    "pendente": "aguardando", "aprovar": "aprovacao", "cotar": "cotacao", "cancelado": "cancelamento",
    "atrasado": "atraso", "divergente": "divergencia", "pagamento": "pagar", "processamento": "processado",
    "vencendo": "vencer", "emergenciai": "emergencial",
}
IGNORAR = {"de", "do", "da", "dos", "das", "no", "na", "nos", "nas", "em", "por", "o", "a", "os", "as", "para",
           "com", "sobre", "ao", "periodo", "obtido", "conseguido", "realizado", "recebido", "total", "(", ")", "e"}
MEDIDAS = {"quantidade", "valor", "taxa", "medio", "custo", "economia", "prazo"}


def sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def chave(texto):
    t = sem_acento(texto.lower())
    for a, b in FRASES:
        t = t.replace(a, b)
    for c in "()/-.,":
        t = t.replace(c, " ")
    palavras = []
    for p in t.split():
        if p in IGNORAR:
            continue
        if p.endswith("oes"):
            p = p[:-3] + "ao"
        elif p == "nfs":
            p = "nf"
        elif len(p) > 3 and p.endswith("s") and not p.endswith("ss"):
            p = p[:-1]
        elif p == "pos":
            p = "po"
        palavras.extend(SINONIMOS.get(p, p).split())
    k = {p for p in palavras if p not in IGNORAR}
    if k & {"economia", "desconto"}:
        k.discard("valor")
    if "medio" in k:
        k.discard("quantidade")
    if not (k & MEDIDAS):
        k.add("quantidade")   # "Pedidos emergenciais" subentende contagem
    return frozenset(k)


def jaccard(a, b):
    return len(a & b) / len(a | b)


class Uniao:
    def __init__(self, n):
        self.p = list(range(n))

    def achar(self, i):
        while self.p[i] != i:
            self.p[i] = self.p[self.p[i]]
            i = self.p[i]
        return i

    def unir(self, i, j):
        self.p[self.achar(i)] = self.achar(j)


def consolidar(df):
    chaves = [chave(t) for t in df["indicador_solicitado"]]
    uf, revisao = Uniao(len(df)), []
    for i, j in combinations(range(len(df)), 2):
        s = jaccard(chaves[i], chaves[j])
        if s >= LIMITE_AUTO:
            uf.unir(i, j)
        elif s >= LIMITE_REVISAO:
            revisao.append((i, j, s))
    df = df.assign(grupo=[uf.achar(i) for i in range(len(df))])
    ids = {g: f"C{n:02d}" for n, g in enumerate(sorted(df["grupo"].unique()), 1)}
    df["grupo"] = df["grupo"].map(ids)
    rev = []
    for i, j, s in revisao:
        gi, gj = df.iloc[i]["grupo"], df.iloc[j]["grupo"]
        if gi != gj:
            rev.append({"grupo_a": gi, "texto_a": df.iloc[i]["indicador_solicitado"],
                        "grupo_b": gj, "texto_b": df.iloc[j]["indicador_solicitado"], "similaridade": round(s, 2)})
    rev = pd.DataFrame(rev).drop_duplicates(["grupo_a", "grupo_b"]).sort_values("similaridade", ascending=False) \
        if rev else pd.DataFrame(columns=["grupo_a", "texto_a", "grupo_b", "texto_b", "similaridade"])
    return df, rev


def montar_catalogo(df):
    linhas = []
    for g, d in df.groupby("grupo"):
        nomes = d["indicador_solicitado"].str.strip().str.capitalize()
        nome = max(nomes, key=len)          # a redação mais completa vira o nome sugerido
        linhas.append({"grupo": g, "nome_sugerido": nome, "pedidos": len(d),
                       "redacoes_diferentes": nomes.str.lower().nunique(),
                       "areas": ", ".join(sorted(d["area_solicitante"].unique()))})
    return pd.DataFrame(linhas).sort_values(["pedidos", "grupo"], ascending=[False, True])


def graficos(cat, n_pedidos):
    fig, ax = figura(7.5, 3.8)
    fig.subplots_adjust(top=0.72, left=0.08, right=0.97, bottom=0.12)
    rot, val = ["Pedidos de indicador\nrecebidos", "Métricas únicas\napós consolidar"], [n_pedidos, len(cat)]
    ax.bar(rot, val, color=[CINZA, AZUL], width=0.5)
    for x, v in enumerate(val):
        ax.text(x, v + n_pedidos * 0.02, str(v), ha="center", fontsize=13, fontweight="bold")
    ax.set_yticks([])
    limpar(ax)
    ax.spines["bottom"].set_visible(True)
    cabecalho(fig, "Menos retrabalho: o mesmo número pedido de formas diferentes",
              f"{n_pedidos} pedidos viraram {len(cat)} métricas candidatas ({(1 - len(cat) / n_pedidos) * 100:.0f}% a menos para construir)")
    fig.savefig(AQUI / "antes_depois.png", facecolor="white")

    top = cat.head(10).sort_values("pedidos")
    fig, ax = figura(9, 5)
    fig.subplots_adjust(top=0.80, left=0.46, right=0.93, bottom=0.07)
    ax.barh(top["nome_sugerido"].str.slice(0, 52), top["pedidos"], color=AZUL, height=0.6)
    for y, (v, r) in enumerate(zip(top["pedidos"], top["redacoes_diferentes"])):
        ax.text(v + 0.05, y, f"{v} pedidos ({r} redações)", va="center", fontsize=8.5)
    ax.set_xlim(0, top["pedidos"].max() * 1.45)
    ax.set_xticks([])
    limpar(ax, base=False)
    cabecalho(fig, "Métricas mais pedidas por áreas diferentes",
              "Cada uma delas precisa ter UMA definição e UM SQL no catálogo")
    fig.savefig(AQUI / "metricas_mais_pedidas.png", facecolor="white")


def main():
    df = pd.read_csv(AQUI / "indicadores_solicitados.csv")
    df, rev = consolidar(df)
    df.to_csv(AQUI / "pedidos_agrupados.csv", index=False)
    cat = montar_catalogo(df)
    cat.to_csv(AQUI / "catalogo_metricas.csv", index=False)
    rev.to_csv(AQUI / "revisao_humana.csv", index=False)
    graficos(cat, len(df))
    multi = (cat["pedidos"] > 1).sum()
    with open(AQUI / "relatorio_consolidacao.md", "w", encoding="utf-8") as f:
        f.write("# Relatório de consolidação (gerado por consolidar.py)\n\n")
        f.write(f"- Pedidos de indicador recebidos: **{len(df)}**\n- Métricas candidatas após consolidar: **{len(cat)}**\n")
        f.write(f"- Métricas pedidas mais de uma vez: **{multi}**\n- Pares para revisão humana: **{len(rev)}**\n")
    print(f"{len(df)} pedidos -> {len(cat)} métricas candidatas; {len(rev)} pares p/ revisão humana")


if __name__ == "__main__":
    main()
