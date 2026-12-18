"""Cria um banco SQLite com vendas FICTÍCIAS de uma loja online (jan a dez/2026).

Uso:  python gerar_dados.py
Saída: vendas.db  (tabelas: clientes, produtos, pedidos, itens_pedido)
"""
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
DB = Path(__file__).parent / "vendas.db"

PRODUTOS = [  # (nome, categoria, custo, preço)
    ("Luminária de mesa", "Casa e decoração", 45, 119.9),
    ("Vaso de cerâmica", "Casa e decoração", 28, 79.9),
    ("Jogo de toalhas", "Casa e decoração", 52, 139.9),
    ("Almofada decorativa", "Casa e decoração", 18, 54.9),
    ("Organizador de gavetas", "Casa e decoração", 22, 64.9),
    ("Quadro decorativo", "Casa e decoração", 35, 99.9),
    ("Fone Bluetooth", "Eletrônicos", 85, 229.9),
    ("Carregador rápido", "Eletrônicos", 24, 79.9),
    ("Caixa de som portátil", "Eletrônicos", 110, 299.9),
    ("Suporte para notebook", "Eletrônicos", 38, 109.9),
    ("Mouse sem fio", "Eletrônicos", 30, 89.9),
    ("Webcam Full HD", "Eletrônicos", 70, 189.9),
    ("Garrafa térmica", "Esporte e lazer", 32, 99.9),
    ("Tapete de yoga", "Esporte e lazer", 40, 119.9),
    ("Kit de elásticos", "Esporte e lazer", 20, 59.9),
    ("Mochila esportiva", "Esporte e lazer", 60, 169.9),
    ("Corda de pular", "Esporte e lazer", 12, 39.9),
    ("Bola de pilates", "Esporte e lazer", 26, 79.9),
    ("Caderno de couro", "Papelaria", 20, 69.9),
    ("Kit de canetas", "Papelaria", 15, 49.9),
    ("Agenda 2027", "Papelaria", 18, 59.9),
    ("Planner semanal", "Papelaria", 10, 34.9),
    ("Marca-texto (12 un.)", "Papelaria", 8, 29.9),
    ("Mochila para notebook", "Papelaria", 75, 199.9),
]
LOCAIS = [
    ("São Paulo", "SP"), ("Campinas", "SP"), ("Rio de Janeiro", "RJ"), ("Niterói", "RJ"),
    ("Belo Horizonte", "MG"), ("Curitiba", "PR"), ("Salvador", "BA"), ("Vitória", "ES"),
]
CANAIS = ["Site", "Marketplace", "WhatsApp", "Loja física"]
PESO_CANAIS = [0.42, 0.33, 0.15, 0.10]
# Sazonalidade: novembro (Black Friday) e dezembro puxam as vendas
PESO_MES = [0.8, 0.75, 0.85, 0.9, 1.0, 0.95, 0.9, 0.95, 1.0, 1.1, 1.8, 1.5]

N_CLIENTES = 420
N_PEDIDOS = 3600
INICIO, FIM = date(2026, 1, 1), date(2026, 12, 31)


def dia_aleatorio():
    dias = (FIM - INICIO).days + 1
    while True:
        d = INICIO + timedelta(days=random.randrange(dias))
        if random.random() < PESO_MES[d.month - 1] / max(PESO_MES):
            return d


def main():
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript(
        """
        CREATE TABLE clientes (id INTEGER PRIMARY KEY, nome TEXT, cidade TEXT, estado TEXT, data_cadastro TEXT);
        CREATE TABLE produtos (id INTEGER PRIMARY KEY, nome TEXT, categoria TEXT, custo REAL, preco REAL);
        CREATE TABLE pedidos  (id INTEGER PRIMARY KEY, cliente_id INTEGER REFERENCES clientes(id),
                               data TEXT, canal TEXT, status TEXT);
        CREATE TABLE itens_pedido (pedido_id INTEGER REFERENCES pedidos(id),
                                   produto_id INTEGER REFERENCES produtos(id),
                                   quantidade INTEGER, preco_unit REAL, desconto REAL);
        """
    )
    con.executemany(
        "INSERT INTO produtos VALUES (?,?,?,?,?)",
        [(i, n, c, custo, preco) for i, (n, c, custo, preco) in enumerate(PRODUTOS, start=1)],
    )
    clientes = []
    for i in range(1, N_CLIENTES + 1):
        cidade, uf = random.choice(LOCAIS)
        cad = INICIO - timedelta(days=random.randint(0, 400))
        clientes.append((i, f"Cliente {i:04d}", cidade, uf, cad.isoformat()))
    con.executemany("INSERT INTO clientes VALUES (?,?,?,?,?)", clientes)

    # Alguns clientes compram muito mais que outros (comportamento real de recompra)
    pesos_cliente = [1 / (k ** 0.55) for k in range(1, N_CLIENTES + 1)]
    ids_cliente = list(range(1, N_CLIENTES + 1))
    random.shuffle(ids_cliente)

    pedidos, itens = [], []
    for pid in range(1, N_PEDIDOS + 1):
        d = dia_aleatorio()
        cliente = random.choices(ids_cliente, weights=pesos_cliente)[0]
        canal = random.choices(CANAIS, weights=PESO_CANAIS)[0]
        status = random.choices(["entregue", "cancelado"], weights=[0.93, 0.07])[0]
        pedidos.append((pid, cliente, d.isoformat(), canal, status))
        for pidx in random.sample(range(1, len(PRODUTOS) + 1), random.choice([1, 1, 2, 2, 3, 4])):
            preco = PRODUTOS[pidx - 1][3]
            if d.month == 11:
                desc = random.choice([0.1, 0.15, 0.2])
            else:
                desc = random.choice([0, 0, 0, 0, 0.05, 0.1])
            itens.append((pid, pidx, random.choice([1, 1, 1, 2, 2, 3]), preco, desc))
    con.executemany("INSERT INTO pedidos VALUES (?,?,?,?,?)", pedidos)
    con.executemany("INSERT INTO itens_pedido VALUES (?,?,?,?,?)", itens)
    con.executescript(
        "CREATE INDEX ix_itens_pedido ON itens_pedido(pedido_id);"
        "CREATE INDEX ix_pedidos_data ON pedidos(data);"
    )
    con.commit()
    con.close()
    print(f"{N_CLIENTES} clientes, {len(PRODUTOS)} produtos, {len(pedidos)} pedidos, {len(itens)} itens -> {DB.name}")


if __name__ == "__main__":
    main()
