"""Gera a lista FICTÍCIA de 'indicadores solicitados' que chegam de várias áreas,
com o mesmo conceito pedido de jeitos diferentes. Também grava o gabarito (para teste).

Saída: indicadores_solicitados.csv, gabarito.csv
"""
import csv
import random
from pathlib import Path

from metricas_base import METRICAS

AQUI = Path(__file__).parent
random.seed(11)
AREAS = ["Compras", "Financeiro", "Diretoria", "Operações", "Jurídico", "Controladoria", "Comercial"]


def main():
    pedidos = []
    for mid, oficial, _, variantes in METRICAS:
        formas = [oficial] + variantes
        # cada métrica é pedida por 2 a 4 áreas diferentes, com redações diferentes
        for forma in random.sample(formas, k=random.randint(2, 4)):
            if random.random() < 0.25:
                forma = forma.upper()
            pedidos.append((mid, forma, random.choice(AREAS)))
    random.shuffle(pedidos)
    with open(AQUI / "indicadores_solicitados.csv", "w", newline="", encoding="utf-8") as f, \
            open(AQUI / "gabarito.csv", "w", newline="", encoding="utf-8") as g:
        w, gw = csv.writer(f), csv.writer(g)
        w.writerow(["id_pedido", "area_solicitante", "indicador_solicitado"])
        gw.writerow(["id_pedido", "metrica_correta"])
        for i, (mid, forma, area) in enumerate(pedidos, 1):
            w.writerow([f"P{i:03d}", area, forma])
            gw.writerow([f"P{i:03d}", mid])
    print(f"{len(pedidos)} pedidos de indicador para {len(METRICAS)} métricas reais")


if __name__ == "__main__":
    main()
