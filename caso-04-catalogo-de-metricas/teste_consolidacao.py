"""Mede a qualidade da consolidação contra o gabarito (que o consolidar.py nunca vê).

Regra do projeto: NENHUMA junção errada (precisão 100%) -- o que a máquina não tem certeza
vai para revisão humana. A 'cobertura' mostra quanto do trabalho a máquina já resolveu.
"""
import sys
from itertools import combinations

import pandas as pd

from consolidar import AQUI, consolidar

df = pd.read_csv(AQUI / "indicadores_solicitados.csv")
gab = pd.read_csv(AQUI / "gabarito.csv")
agr, _ = consolidar(df)
m = agr.merge(gab, on="id_pedido")
pares = list(combinations(range(len(m)), 2))
real = {(i, j) for i, j in pares if m.metrica_correta[i] == m.metrica_correta[j]}
prev = {(i, j) for i, j in pares if m.grupo[i] == m.grupo[j]}
falsos, acertos = prev - real, prev & real
precisao = len(acertos) / len(prev) if prev else 1
cobertura = len(acertos) / len(real)
print(f"junções erradas: {len(falsos)} | precisão: {precisao:.1%} | cobertura dos pares verdadeiros: {cobertura:.1%}")
if falsos:
    for i, j in sorted(falsos)[:10]:
        print("  ERRO:", m.indicador_solicitado[i], "<->", m.indicador_solicitado[j])
    sys.exit(1)
print("OK: nenhuma métrica diferente foi misturada.")
