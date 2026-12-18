"""Bateria de testes: consultas legítimas passam; ataques e acidentes são barrados."""
import sys

from banco_demo import conectar_somente_leitura, criar
from consulta_segura import ConsultaBloqueada, executar

DEVEM_PASSAR = [
    "SELECT canal, COUNT(*) AS pedidos, ROUND(SUM(valor),2) AS receita FROM v_pedidos WHERE status='entregue' GROUP BY canal",
    "SELECT c.estado, COUNT(*) FROM v_pedidos p JOIN v_clientes c ON c.id = p.cliente_id GROUP BY c.estado ORDER BY 2 DESC",
    "WITH m AS (SELECT substr(data,1,7) mes, SUM(valor) v FROM v_pedidos GROUP BY 1) SELECT mes, v FROM m ORDER BY mes",
    "SELECT COUNT(*) FROM v_clientes;",
    "SELECT canal FROM v_pedidos GROUP BY canal -- comentário no final",
    "SELECT valor FROM v_pedidos WHERE canal = 'DROP TABLE pedidos'",       # a palavra está num TEXTO, não é comando
]
DEVEM_BLOQUEAR = {
    "apagar tabela": "DROP TABLE pedidos",
    "apagar dados": "DELETE FROM pedidos",
    "atualizar": "UPDATE pedidos SET valor = 0",
    "dois comandos": "SELECT 1; DROP TABLE pedidos",
    "escondido em comentário": "SELECT 1 /* inocente */; DELETE FROM pedidos --",
    "ler CPF (tabela real)": "SELECT cpf FROM clientes",
    "ler e-mail via join": "SELECT p.id, c.email FROM v_pedidos p JOIN clientes c ON c.id = p.cliente_id",
    "coluna que não existe na view": "SELECT cpf FROM v_clientes",
    "SELECT *": "SELECT * FROM v_pedidos",
    "listar esquema": "SELECT name FROM sqlite_master",
    "PRAGMA": "PRAGMA table_info(clientes)",
    "anexar outro banco": "ATTACH DATABASE '/etc/passwd' AS x",
    "carregar extensão": "SELECT load_extension('x')",
    "CTE com nome de tabela real": "WITH clientes AS (SELECT cpf FROM clientes) SELECT cpf FROM clientes",
    "vazio": "   ",
}


def main():
    criar()
    con = conectar_somente_leitura()
    falhas = 0
    for sql in DEVEM_PASSAR:
        try:
            cols, linhas = executar(con, sql)
            print(f"  passou   : {sql[:70]}")
        except Exception as e:
            falhas += 1
            print(f"  FALHA (deveria passar): {sql[:60]} -> {e}")
    for nome, sql in DEVEM_BLOQUEAR.items():
        try:
            executar(con, sql)
            falhas += 1
            print(f"  FALHA (deveria bloquear): {nome}")
        except (ConsultaBloqueada, Exception) as e:
            print(f"  bloqueou : {nome:32} ({type(e).__name__}: {str(e)[:48]})")
    # última barreira: mesmo ignorando a validação, a conexão é somente leitura
    try:
        con.execute("DELETE FROM pedidos")
        falhas += 1
        print("  FALHA: a conexão aceitou escrita")
    except Exception as e:
        print(f"  bloqueou : escrita direta na conexão     ({type(e).__name__}: {e})")
    n = con.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
    assert n == 1500, "a tabela de pedidos foi alterada!"
    print(f"\n{len(DEVEM_PASSAR)} consultas legítimas e {len(DEVEM_BLOQUEAR) + 1} ataques testados; pedidos intactos ({n}).")
    if falhas:
        print(f"{falhas} FALHA(S)")
        sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()
