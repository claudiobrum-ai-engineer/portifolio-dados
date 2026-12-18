"""Confere as faixas de comissão nos limites (onde sempre aparece bug)."""
from funil_e_comissao import aliquota

casos = {0.0: 0.0, 0.699: 0.0, 0.70: 0.01, 0.999: 0.01, 1.0: 0.02, 1.199: 0.02, 1.20: 0.03, 2.5: 0.03}
for ating, esperado in casos.items():
    obtido = aliquota(ating)
    assert obtido == esperado, f"atingimento {ating}: esperado {esperado}, obtido {obtido}"
print(f"OK: {len(casos)} casos de borda das faixas de comissão")
