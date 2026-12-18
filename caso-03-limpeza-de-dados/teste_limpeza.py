"""Compara clientes_limpo.csv com o gabarito: a limpeza tem que devolver exatamente o esperado.

Uso:  python gerar_bagunca.py && python limpar.py && python teste_limpeza.py
"""
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).parent
CAMPOS = ["nome", "email", "telefone", "estado", "data_cadastro", "valor_compra"]


def carregar(nome):
    df = pd.read_csv(AQUI / nome, dtype=str, keep_default_na=False)
    df["valor_compra"] = df["valor_compra"].map(lambda v: f"{float(v):.2f}" if v else "")
    return df[CAMPOS].sort_values(CAMPOS).reset_index(drop=True)


def main():
    limpo, esperado = carregar("clientes_limpo.csv"), carregar("gabarito.csv")
    assert len(limpo) == len(esperado), f"linhas: {len(limpo)} obtidas x {len(esperado)} esperadas"
    erros = (limpo != esperado).any(axis=1)
    if erros.any():
        print("DIFERENÇAS (primeiras 5):")
        print(pd.concat([limpo[erros].head(5), esperado[erros].head(5)], keys=["obtido", "esperado"]))
        raise SystemExit(1)
    print(f"OK: {len(limpo)} linhas idênticas ao gabarito em {len(CAMPOS)} colunas.")


if __name__ == "__main__":
    main()
