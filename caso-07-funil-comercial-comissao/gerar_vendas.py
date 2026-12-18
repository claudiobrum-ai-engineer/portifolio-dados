"""Gera dados FICTÍCIOS de um time comercial: oportunidades de 8 vendedores em 2026 (funil por etapa),
metas mensais e as regras de comissão.
Saída: oportunidades.csv, metas.csv
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

AQUI = Path(__file__).parent
random.seed(314)
VENDEDORES = {"Ana": 1.25, "Bruno": 1.0, "Carla": 1.1, "Diego": 0.8, "Elisa": 1.0, "Fábio": 0.7, "Gabi": 0.95, "Hugo": 0.9}
ORIGENS = [("Indicação", 0.30, 1.5), ("Site", 0.30, 1.0), ("Prospecção ativa", 0.25, 0.6), ("Evento", 0.15, 0.9)]
META_MENSAL = 20000


def main():
    linhas, n = [], 0
    for vend, skill in VENDEDORES.items():
        for _ in range(int(240 * min(skill, 1.1))):
            n += 1
            origem = random.choices([o[0] for o in ORIGENS], [o[1] for o in ORIGENS])[0]
            mult_orig = next(o[2] for o in ORIGENS if o[0] == origem)
            criado = date(2026, 1, 1) + timedelta(days=random.randrange(350))
            p_prop = min(0.9, 0.45 * skill * (0.8 + 0.2 * mult_orig))
            p_fech = min(0.8, 0.45 * skill * mult_orig)
            etapa = "Lead"
            valor = round(random.lognormvariate(8.9, 0.5), -1)
            if random.random() < 0.55 * (0.8 + 0.2 * skill):
                etapa = "Oportunidade"
                if random.random() < p_prop:
                    etapa = "Proposta"
                    if random.random() < p_fech:
                        etapa = "Fechado"
            ciclo = random.randint(8, 60)
            fechamento = (criado + timedelta(days=ciclo)).isoformat() if etapa == "Fechado" else ""
            if etapa == "Fechado" and date.fromisoformat(fechamento) > date(2026, 12, 18):
                etapa, fechamento = "Proposta", ""
            linhas.append([f"OP{n:04d}", vend, origem, etapa, criado.isoformat(), fechamento, valor])
    with open(AQUI / "oportunidades.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "vendedor", "origem", "etapa_atual", "criado_em", "fechado_em", "valor"])
        w.writerows(linhas)
    with open(AQUI / "metas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["vendedor", "meta_mensal"])
        for v in VENDEDORES:
            w.writerow([v, META_MENSAL])
    print(f"{len(linhas)} oportunidades de {len(VENDEDORES)} vendedores")


if __name__ == "__main__":
    main()
