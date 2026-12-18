"""Gera ~900 chamados FICTÍCIOS de um time de dados (estilo Jira), jan-dez/2026.

Em set/2026 o time passa a usar um processo novo (campos obrigatórios, triagem semanal e
painel de SLA); a base simula uma melhora gradual depois disso.
Saída: chamados.csv
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

AQUI = Path(__file__).parent
random.seed(2026)

SLA_H = {"Crítica": 8, "Alta": 24, "Média": 72, "Baixa": 120}   # horas corridas
TIPOS = [("Bug em dashboard", 0.18), ("Dashboard novo", 0.17), ("Ajuste em relatório", 0.30),
         ("Acesso/permissão", 0.15), ("Dúvida de dados", 0.20)]
SQUADS = ["Comercial", "Financeiro", "Marketing", "Operações", "Compras"]
PRIOR = [("Crítica", 0.07), ("Alta", 0.23), ("Média", 0.50), ("Baixa", 0.20)]
INICIO_PROCESSO = datetime(2026, 9, 1)


def sorteio(opcoes):
    r, acc = random.random(), 0
    for nome, p in opcoes:
        acc += p
        if r <= acc:
            return nome
    return opcoes[-1][0]


def main():
    linhas = []
    for i in range(1, 901):
        criado = datetime(2026, 1, 1) + timedelta(minutes=random.randrange(60 * 24 * 350))
        prior, tipo, squad = sorteio(PRIOR), sorteio(TIPOS), random.choice(SQUADS)
        sla = SLA_H[prior]
        novo = criado >= INICIO_PROCESSO
        # antes: média ~1.35x o SLA e muita variação; depois: ~0.8x do SLA e menos variação
        fator = random.lognormvariate(-0.25 if novo else 0.1, 0.55 if novo else 0.8)
        horas = sla * fator
        if tipo == "Dashboard novo":
            horas *= 1.6
        resolvido = criado + timedelta(hours=horas)
        aberto = resolvido > datetime(2026, 12, 18, 12) or (criado > datetime(2026, 10, 1) and random.random() < 0.12)
        linhas.append([f"DAD-{i:04d}", tipo, squad, prior, sla, criado.isoformat(timespec="minutes"),
                       "" if aberto else resolvido.isoformat(timespec="minutes")])
    linhas.sort(key=lambda r: r[5])
    with open(AQUI / "chamados.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["chamado", "tipo", "squad", "prioridade", "sla_horas", "criado_em", "resolvido_em"])
        w.writerows(linhas)
    print(f"{len(linhas)} chamados -> chamados.csv")


if __name__ == "__main__":
    main()
