"""Cada métrica aprovada no catálogo ganha UM SQL oficial. Aqui, 9 delas rodam sobre uma
tabela FICTÍCIA de pedidos de compra, para provar que a definição é executável.

Saída: catalogo_sql_validado.csv  (métrica, definição, SQL, resultado do último mês)
"""
import csv
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

AQUI = Path(__file__).parent

SQLS = {
    "Valor total comprado": ("Soma dos pedidos não cancelados.",
        "SELECT ROUND(SUM(valor),2) FROM compras WHERE status<>'cancelado' AND strftime('%Y-%m',data_pedido)=:mes"),
    "Quantidade de pedidos de compra": ("Pedidos emitidos no mês.",
        "SELECT COUNT(*) FROM compras WHERE strftime('%Y-%m',data_pedido)=:mes"),
    "Ticket médio do pedido de compra": ("Valor total comprado / pedidos não cancelados.",
        "SELECT ROUND(AVG(valor),2) FROM compras WHERE status<>'cancelado' AND strftime('%Y-%m',data_pedido)=:mes"),
    "Prazo médio de entrega (dias)": ("Dias entre pedido e entrega.",
        "SELECT ROUND(AVG(julianday(data_entrega)-julianday(data_pedido)),1) FROM compras "
        "WHERE data_entrega IS NOT NULL AND strftime('%Y-%m',data_pedido)=:mes"),
    "Taxa de entrega no prazo": ("Entregas até a data prometida / entregas realizadas.",
        "SELECT ROUND(AVG(data_entrega<=data_prometida),3) FROM compras "
        "WHERE data_entrega IS NOT NULL AND strftime('%Y-%m',data_pedido)=:mes"),
    "Taxa de cancelamento de pedidos": ("Cancelados / emitidos.",
        "SELECT ROUND(AVG(status='cancelado'),3) FROM compras WHERE strftime('%Y-%m',data_pedido)=:mes"),
    "Economia obtida em negociação (R$)": ("Preço de referência menos valor pago.",
        "SELECT ROUND(SUM(valor_referencia-valor),2) FROM compras WHERE status<>'cancelado' AND strftime('%Y-%m',data_pedido)=:mes"),
    "Percentual de compras emergenciais": ("Pedidos emergenciais / emitidos.",
        "SELECT ROUND(AVG(emergencial),3) FROM compras WHERE strftime('%Y-%m',data_pedido)=:mes"),
    "Valor comprado fora de contrato": ("Pedidos sem contrato vinculado.",
        "SELECT ROUND(SUM(valor),2) FROM compras WHERE status<>'cancelado' AND contrato_id IS NULL AND strftime('%Y-%m',data_pedido)=:mes"),
}


def banco():
    random.seed(5)
    con = sqlite3.connect(":memory:")
    con.execute("""CREATE TABLE compras(id INTEGER, fornecedor_id INT, data_pedido TEXT, data_prometida TEXT,
                   data_entrega TEXT, valor REAL, valor_referencia REAL, status TEXT, emergencial INT, contrato_id INT)""")
    linhas = []
    for i in range(1, 1501):
        d = date(2026, 1, 1) + timedelta(days=random.randrange(334))
        prom = d + timedelta(days=random.randint(5, 20))
        cancel = random.random() < 0.05
        entrega = None if cancel or random.random() < 0.03 else prom + timedelta(days=random.randint(-4, 6))
        valor = round(random.uniform(300, 9000), 2)
        linhas.append((i, random.randint(1, 80), d.isoformat(), prom.isoformat(), entrega.isoformat() if entrega else None,
                       valor, round(valor * random.uniform(1.0, 1.15), 2), "cancelado" if cancel else "ativo",
                       int(random.random() < 0.08), None if random.random() < 0.22 else random.randint(1, 30)))
    con.executemany("INSERT INTO compras VALUES (?,?,?,?,?,?,?,?,?,?)", linhas)
    return con


def main():
    con = banco()
    with open(AQUI / "catalogo_sql_validado.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["metrica", "definicao", "resultado_2026_11", "sql"])
        for nome, (definicao, sql) in SQLS.items():
            r = con.execute(sql, {"mes": "2026-11"}).fetchone()[0]
            assert r is not None, nome
            w.writerow([nome, definicao, r, sql])
            print(f"{nome}: {r}")


if __name__ == "__main__":
    main()
