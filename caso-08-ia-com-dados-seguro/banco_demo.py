"""Cria um banco SQLite FICTÍCIO com dados sensíveis (nome, CPF, e-mail) e as views seguras."""
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

AQUI = Path(__file__).parent
ARQ = AQUI / "demo.db"


def criar():
    random.seed(1)
    if ARQ.exists():
        ARQ.unlink()
    con = sqlite3.connect(ARQ)
    con.executescript("""
        CREATE TABLE clientes(id INTEGER PRIMARY KEY, nome TEXT, cpf TEXT, email TEXT, cidade TEXT, estado TEXT, segmento TEXT, criado_em TEXT);
        CREATE TABLE pedidos(id INTEGER PRIMARY KEY, cliente_id INT, data TEXT, valor REAL, status TEXT, canal TEXT);
        CREATE VIEW v_clientes AS SELECT id, cidade, estado, segmento, criado_em FROM clientes;
        CREATE VIEW v_pedidos  AS SELECT id, cliente_id, data, valor, status, canal FROM pedidos;
    """)
    cidades = [("São Paulo", "SP"), ("Rio de Janeiro", "RJ"), ("Belo Horizonte", "MG"), ("Curitiba", "PR"), ("Recife", "PE")]
    for i in range(1, 301):
        c, uf = random.choice(cidades)
        con.execute("INSERT INTO clientes VALUES (?,?,?,?,?,?,?,?)",
                    (i, f"Cliente Fictício {i}", f"000.000.{i:03d}-00", f"cliente{i}@exemplo.com", c, uf,
                     random.choice(["Varejo", "Atacado", "Serviços"]), (date(2024, 1, 1) + timedelta(days=random.randrange(700))).isoformat()))
    for i in range(1, 1501):
        con.execute("INSERT INTO pedidos VALUES (?,?,?,?,?,?)",
                    (i, random.randint(1, 300), (date(2026, 1, 1) + timedelta(days=random.randrange(350))).isoformat(),
                     round(random.uniform(50, 2500), 2), random.choice(["entregue", "entregue", "entregue", "cancelado", "enviado"]),
                     random.choice(["Site", "Marketplace", "WhatsApp"])))
    con.commit()
    con.close()


def conectar_somente_leitura():
    """Conexão que NÃO consegue escrever, mesmo que alguém tente."""
    return sqlite3.connect(f"file:{ARQ}?mode=ro", uri=True)


if __name__ == "__main__":
    criar()
    print("demo.db criado")
