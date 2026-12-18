"""Gera uma planilha de clientes BAGUNÇADA (dados fictícios) e o gabarito correto.

Uso:  python gerar_bagunca.py
Saída: clientes_sujo.csv  (entrada do caso)
       gabarito.csv       (como deveria ficar; usado só em teste_limpeza.py)
"""
import csv
import random
import unicodedata
from datetime import date, timedelta
from pathlib import Path

random.seed(2026)
AQUI = Path(__file__).parent

NOMES = ["Ana", "Bruno", "Carla", "Daniel", "Eduarda", "Felipe", "Gabriela", "Henrique", "Isabela",
         "João", "Karina", "Lucas", "Marina", "Nicolas", "Olívia", "Pedro", "Rafaela", "Thiago", "Vitória"]
SOBRENOMES = ["Silva", "Souza", "Oliveira", "Santos", "Pereira", "Lima", "Carvalho", "Almeida", "Ribeiro",
              "Gomes", "Martins", "Rocha", "Barbosa", "Araújo"]
PARTICULAS = ["da", "de", "dos", "das"]
ESTADOS = {"RJ": "Rio de Janeiro", "SP": "São Paulo", "MG": "Minas Gerais",
           "ES": "Espírito Santo", "PR": "Paraná", "BA": "Bahia"}
DDD = {"RJ": "21", "SP": "11", "MG": "31", "ES": "27", "PR": "41", "BA": "71"}
N = 260


def sem_acento(txt):
    return "".join(c for c in unicodedata.normalize("NFD", txt) if unicodedata.category(c) != "Mn")


def nome_aleatorio():
    partes = [random.choice(NOMES)]
    if random.random() < 0.4:
        partes.append(random.choice(PARTICULAS))
    partes += [random.choice(SOBRENOMES)]
    if random.random() < 0.3:
        partes.append(random.choice(SOBRENOMES))
    return " ".join(partes)


def telefone_formatado(ddd, resto):
    return f"({ddd}) {resto[:5]}-{resto[5:]}"


def sujar_nome(n):
    return random.choice([n.upper(), n.lower(), "  " + n + " ", n.replace(" ", "  "), n])


def sujar_email(e):
    return random.choice([e.upper(), " " + e + " ", e, e, e])


def sujar_telefone(ddd, resto):
    return random.choice([
        f"{ddd}{resto}",
        f"({ddd}) {resto[:5]}-{resto[5:]}",
        f"+55 {ddd} {resto[:5]}-{resto[5:]}",
        f"{ddd} {resto[:5]} {resto[5:]}",
    ])


def sujar_estado(uf):
    return random.choice([uf, uf.lower(), ESTADOS[uf], ESTADOS[uf].lower(), sem_acento(ESTADOS[uf]),
                          f"{uf[0]}.{uf[1]}."])


def sujar_data(d):
    return random.choice([
        d.strftime("%Y-%m-%d"), d.strftime("%d/%m/%Y"), d.strftime("%d-%m-%Y"), d.strftime("%d/%m/%y"),
    ])


def sujar_valor(v):
    inteiro, dec = f"{v:.2f}".split(".")
    milhar = f"{int(inteiro):,}".replace(",", ".")
    return random.choice([
        f"R$ {milhar},{dec}", f"{inteiro}.{dec}", f"{milhar},{dec}", f"{inteiro},{dec}", f"R${inteiro},{dec}",
    ])


def main():
    verdadeiros, sujos = [], []
    emails_usados = set()
    for i in range(N):
        nome = nome_aleatorio()
        uf = random.choice(list(ESTADOS))
        base = sem_acento(nome).lower().replace(" ", ".")
        email = f"{base}{i}@exemplo.com.br"
        emails_usados.add(email)
        resto = "9" + "".join(random.choices("0123456789", k=8))
        data = date(2026, 1, 1) + timedelta(days=random.randint(0, 340))
        valor = None if random.random() < 0.04 else round(random.uniform(35, 4800), 2)

        email_ok = random.random() > 0.05
        tel_ok = random.random() > 0.06
        # Verdade (o que a limpeza deve devolver)
        verdadeiros.append({
            "nome": nome, "email": email if email_ok else "", "telefone":
            telefone_formatado(DDD[uf], resto) if tel_ok else "", "estado": uf,
            "data_cadastro": data.isoformat(), "valor_compra": "" if valor is None else f"{valor:.2f}",
        })
        # Versão suja
        email_sujo = sujar_email(email) if email_ok else email.replace("@", "")
        tel_sujo = sujar_telefone(DDD[uf], resto) if tel_ok else f"{resto[:5]}-{resto[5:]}"
        sujos.append({
            "nome": sujar_nome(nome), "email": email_sujo, "telefone": tel_sujo, "estado": sujar_estado(uf),
            "data_cadastro": sujar_data(data), "valor_compra": "" if valor is None else sujar_valor(valor),
        })

    # Duplicatas (mesmo cliente digitado de novo, só entre quem tem e-mail válido)
    candidatos = [i for i, v in enumerate(verdadeiros) if v["email"]]
    for i in random.sample(candidatos, 18):
        d = dict(sujos[i])
        d["nome"] = sujar_nome(verdadeiros[i]["nome"])
        d["email"] = sujar_email(verdadeiros[i]["email"])
        sujos.append(d)

    # Linhas totalmente em branco espalhadas
    for _ in range(9):
        sujos.insert(random.randint(0, len(sujos)), {k: "" for k in sujos[0]})

    campos = list(sujos[0])
    with open(AQUI / "clientes_sujo.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(sujos)
    with open(AQUI / "gabarito.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(verdadeiros)
    print(f"{len(sujos)} linhas sujas (incl. 18 duplicatas e 9 em branco); gabarito com {len(verdadeiros)}")


if __name__ == "__main__":
    main()
