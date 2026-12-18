"""Limpa e padroniza clientes_sujo.csv e gera clientes_limpo.csv + relatorio_limpeza.md.

Uso:  python limpar.py [entrada.csv] [saida.csv]

Regras (todas explicadas no relatório):
- nomes em formato "Maria da Silva"; e-mails em minúsculas e validados;
- telefone no padrão (DD) 9XXXX-XXXX; sem DDD ou incompleto vira vazio (e é contado);
- estado em sigla (UF); datas no padrão AAAA-MM-DD, lendo 05/03/2026 como DIA/MÊS/ANO;
- valor em número (R$ 1.234,56 -> 1234.56); duplicatas pelo e-mail, mantendo o cadastro mais recente.
"""
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).parent
PARTICULAS = {"da", "de", "do", "dos", "das", "e"}
UF = {"RJ": "RJ", "SP": "SP", "MG": "MG", "ES": "ES", "PR": "PR", "BA": "BA"}
NOME_PARA_UF = {"rio de janeiro": "RJ", "sao paulo": "SP", "minas gerais": "MG",
                "espirito santo": "ES", "parana": "PR", "bahia": "BA"}
FORMATOS_DATA = ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y"]
REGEX_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def sem_acento(txt):
    return "".join(c for c in unicodedata.normalize("NFD", txt) if unicodedata.category(c) != "Mn")


def limpar_nome(v):
    if not isinstance(v, str) or not v.strip():
        return None
    palavras = v.split()
    saida = [p.lower() if (i > 0 and p.lower() in PARTICULAS) else p.capitalize()
             for i, p in enumerate(palavras)]
    return " ".join(saida)


def limpar_email(v):
    if not isinstance(v, str):
        return None
    e = v.strip().lower()
    return e if REGEX_EMAIL.match(e) else None


def limpar_telefone(v):
    if not isinstance(v, str):
        return None
    d = re.sub(r"\D", "", v)
    if len(d) == 13 and d.startswith("55"):
        d = d[2:]
    if len(d) != 11:  # sem DDD ou incompleto
        return None
    return f"({d[:2]}) {d[2:7]}-{d[7:]}"


def limpar_estado(v):
    if not isinstance(v, str):
        return None
    chave = sem_acento(v).lower().replace(".", "").strip()
    if chave.upper() in UF:
        return UF[chave.upper()]
    return NOME_PARA_UF.get(chave)


def limpar_data(serie):
    saida = pd.Series(pd.NaT, index=serie.index, dtype="datetime64[ns]")
    texto = serie.astype("string").str.strip()
    for fmt in FORMATOS_DATA:
        faltam = saida.isna() & texto.notna()
        if not faltam.any():
            break
        saida = saida.fillna(pd.to_datetime(texto.where(faltam), format=fmt, errors="coerce"))
    return saida


def limpar_valor(v):
    if not isinstance(v, str) or not v.strip():
        return None
    t = re.sub(r"[^\d.,]", "", v)
    if "," in t:                      # 1.234,56 ou 1234,56
        t = t.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", t):  # 1.234 (milhar sem decimais)
        t = t.replace(".", "")
    try:
        return round(float(t), 2)
    except ValueError:
        return None


def limpar(df):
    relatorio = {"linhas_lidas": len(df)}
    df = df.copy()
    em_branco = df.isna().all(axis=1) | (df.fillna("").astype(str).apply(lambda c: c.str.strip()).eq("").all(axis=1))
    relatorio["linhas_em_branco_removidas"] = int(em_branco.sum())
    df = df[~em_branco].reset_index(drop=True)

    df["nome"] = df["nome"].map(limpar_nome)
    email_antes = df["email"].notna() & df["email"].astype(str).str.strip().ne("")
    df["email"] = df["email"].map(limpar_email)
    relatorio["emails_invalidos_esvaziados"] = int((email_antes & df["email"].isna()).sum())
    tel_antes = df["telefone"].notna() & df["telefone"].astype(str).str.strip().ne("")
    df["telefone"] = df["telefone"].map(limpar_telefone)
    relatorio["telefones_invalidos_esvaziados"] = int((tel_antes & df["telefone"].isna()).sum())
    df["estado"] = df["estado"].map(limpar_estado)
    df["data_cadastro"] = limpar_data(df["data_cadastro"])
    relatorio["datas_nao_reconhecidas"] = int(df["data_cadastro"].isna().sum())
    df["valor_compra"] = df["valor_compra"].map(limpar_valor)

    # Duplicatas: mesmo e-mail; fica o cadastro mais recente (linhas sem e-mail nunca são duplicatas)
    ordenado = df.sort_values("data_cadastro", kind="stable")
    manter = ordenado[ordenado["email"].notna()].drop_duplicates("email", keep="last").index
    dup = df["email"].notna() & ~df.index.isin(manter)
    relatorio["duplicatas_removidas"] = int(dup.sum())
    df = df[~dup].reset_index(drop=True)
    relatorio["linhas_finais"] = len(df)
    df["data_cadastro"] = df["data_cadastro"].dt.strftime("%Y-%m-%d")
    return df, relatorio


def escrever_relatorio(rel, caminho):
    linhas = [
        "# Relatório de limpeza", "",
        "| Item | Quantidade |", "|---|---|",
        f"| Linhas lidas | {rel['linhas_lidas']} |",
        f"| Linhas em branco removidas | {rel['linhas_em_branco_removidas']} |",
        f"| Duplicatas removidas (mesmo e-mail) | {rel['duplicatas_removidas']} |",
        f"| E-mails inválidos esvaziados | {rel['emails_invalidos_esvaziados']} |",
        f"| Telefones inválidos esvaziados | {rel['telefones_invalidos_esvaziados']} |",
        f"| Datas não reconhecidas | {rel['datas_nao_reconhecidas']} |",
        f"| **Linhas finais** | **{rel['linhas_finais']}** |", "",
        "Telefone sem DDD ou incompleto não é adivinhado: vira vazio e entra na contagem acima,",
        "para você decidir se vale ligar de volta e completar o cadastro.",
    ]
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main():
    entrada = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "clientes_sujo.csv"
    saida = Path(sys.argv[2]) if len(sys.argv) > 2 else AQUI / "clientes_limpo.csv"
    df = pd.read_csv(entrada, dtype=str, keep_default_na=False, na_values=[""])
    limpo, rel = limpar(df)
    limpo.to_csv(saida, index=False, encoding="utf-8")
    escrever_relatorio(rel, AQUI / "relatorio_limpeza.md")
    print(rel)


if __name__ == "__main__":
    main()
