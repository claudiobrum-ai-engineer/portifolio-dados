"""Camada de segurança entre um assistente de IA e o banco de dados.

Ideia: a IA escreve SQL, mas NUNCA fala direto com o banco. Tudo passa por aqui:
  1. só 1 comando, e só SELECT (ou WITH ... SELECT)
  2. palavras perigosas bloqueadas (DROP, ATTACH, PRAGMA, ...), mesmo escondidas em comentários
  3. só VIEWS liberadas (allowlist) -> dados sensíveis (nome, CPF, e-mail) nem existem para a IA
  4. LIMIT forçado e tempo máximo de execução
  5. conexão aberta em modo SOMENTE LEITURA (a última barreira, vale mesmo se 1-4 falharem)
Em produção na nuvem, a 5ª barreira é uma conta de serviço com permissão apenas de leitura.
"""
import re
import sqlite3
import time

MAX_LINHAS = 200
MAX_SEGUNDOS = 3.0
PROIBIDAS = ["insert", "update", "delete", "drop", "alter", "create", "replace", "attach", "detach", "pragma",
             "vacuum", "reindex", "truncate", "grant", "load_extension", "sqlite_master", "sqlite_schema"]
# A IA só enxerga VIEWS que expõem as colunas seguras (as tabelas reais, com nome/CPF/e-mail, ficam fora)
PERMITIDO = {
    "v_clientes": {"id", "cidade", "estado", "segmento", "criado_em"},
    "v_pedidos": {"id", "cliente_id", "data", "valor", "status", "canal"},
}


class ConsultaBloqueada(Exception):
    pass


def _sem_comentarios_e_textos(sql):
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    sql = re.sub(r"--[^\n]*", " ", sql)
    return re.sub(r"'(?:[^']|'')*'", "''", sql)           # tira o conteúdo de strings


def validar(sql, objetos_reais=()):
    """Levanta ConsultaBloqueada se o SQL não for seguro."""
    limpo = _sem_comentarios_e_textos(sql).strip().rstrip(";").strip()
    if not limpo:
        raise ConsultaBloqueada("consulta vazia")
    if ";" in limpo:
        raise ConsultaBloqueada("apenas um comando por vez")
    baixo = limpo.lower()
    if not re.match(r"^(select|with)\b", baixo):
        raise ConsultaBloqueada("só é permitido SELECT")
    for palavra in PROIBIDAS:
        if re.search(rf"\b{palavra}\b", baixo):
            raise ConsultaBloqueada(f"palavra não permitida: {palavra}")
    tabelas = set(re.findall(r"\b(?:from|join)\s+([a-z_][a-z0-9_]*)", baixo))
    ctes = set(re.findall(r"\b([a-z_][a-z0-9_]*)\s+as\s*\(", baixo))     # nomes criados pelo próprio WITH
    for c in ctes & set(objetos_reais):     # WITH clientes AS (SELECT cpf FROM clientes): esconderia a tabela real
        raise ConsultaBloqueada(f"nome de CTE igual ao de uma tabela real: {c}")
    for t in tabelas - ctes:
        if t not in PERMITIDO:
            raise ConsultaBloqueada(f"tabela não liberada: {t}")
    if re.search(r"\*", re.sub(r"count\s*\(\s*\*\s*\)", "", baixo)):
        raise ConsultaBloqueada("liste as colunas (SELECT * não é permitido)")


def executar(con, sql):
    """Valida, força LIMIT e roda com limite de tempo. Retorna (colunas, linhas)."""
    reais = {r[0].lower() for r in con.execute("SELECT name FROM sqlite_master")}
    validar(sql, reais - set(PERMITIDO))           # levanta ConsultaBloqueada se algo estiver errado
    limpo = sql.strip().rstrip(";").strip()        # executa o SQL ORIGINAL (a versão "limpa" é só para a análise)
    if not re.search(r"\blimit\s+\d+\s*$", limpo, flags=re.I):
        limpo = f"SELECT * FROM (\n{limpo}\n) LIMIT {MAX_LINHAS}"
    fim = time.monotonic() + MAX_SEGUNDOS
    con.set_progress_handler(lambda: 1 if time.monotonic() > fim else 0, 10000)
    try:
        cur = con.execute(limpo)
        linhas = cur.fetchmany(MAX_LINHAS)
        return [d[0] for d in cur.description], linhas
    except sqlite3.OperationalError as e:
        raise ConsultaBloqueada(f"erro ou tempo excedido: {e}") from e
    finally:
        con.set_progress_handler(None, 0)


# ---- "ferramentas" no formato que um assistente (ex.: via MCP) enxerga ----------------------
def ferramenta_listar_tabelas():
    return {t: sorted(c) for t, c in PERMITIDO.items()}


def ferramenta_consultar(con, sql):
    colunas, linhas = executar(con, sql)
    return {"colunas": colunas, "linhas": linhas, "truncado": len(linhas) >= MAX_LINHAS}
