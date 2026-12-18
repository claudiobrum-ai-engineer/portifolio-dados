"""Gera 12.000 contatos FICTÍCIOS de atendimento (URA, Bot, WhatsApp, Humano) com a mensagem
do cliente em texto livre, o motivo real, se o bot resolveu e a nota (CSAT).
Saída: contatos.csv
"""
import csv
import random
from pathlib import Path

AQUI = Path(__file__).parent
random.seed(77)

# motivo: (peso, chance do bot resolver, CSAT médio quando resolve no bot, frases)
MOTIVOS = {
    "segunda_via_fatura": (0.24, 0.88, 4.5, ["preciso da segunda via da fatura", "manda o boleto de novo por favor",
                           "perdi meu boleto, consegue reenviar?", "quero a 2a via da conta"]),
    "status_pedido":      (0.18, 0.80, 4.4, ["cade meu pedido?", "quero saber onde esta minha entrega",
                           "meu pedido ainda nao chegou, qual o status", "rastreio da compra por favor"]),
    "duvida_fatura":      (0.14, 0.35, 3.6, ["nao entendi essa cobranca na fatura", "veio um valor diferente na minha conta",
                           "tem uma cobranca que nao reconheco", "porque minha fatura aumentou?"]),
    "suporte_tecnico":    (0.16, 0.30, 3.4, ["minha internet esta lenta", "o produto nao liga mais",
                           "esta dando erro no aplicativo", "nao consigo acessar, deu problema"]),
    "cancelamento":       (0.10, 0.05, 2.9, ["quero cancelar meu plano", "preciso cancelar o contrato",
                           "desejo encerrar minha assinatura", "como faco pra cancelar tudo"]),
    "troca_devolucao":    (0.08, 0.40, 3.7, ["quero trocar o produto", "preciso devolver minha compra",
                           "veio errado, quero devolucao", "como faco a troca do item"]),
    "alterar_cadastro":   (0.10, 0.75, 4.3, ["quero mudar meu endereco", "atualizar telefone no cadastro",
                           "trocar o email da conta", "preciso corrigir meus dados cadastrais"]),
}
CANAIS = [("WhatsApp", 0.42), ("Bot do app", 0.28), ("URA", 0.30)]
RUIDO = ["", "", "oi, ", "bom dia, ", "por favor ", "urgente: ", "ola! "]


def sorteio(pares):
    r, acc = random.random(), 0
    for k, p in pares:
        acc += p
        if r <= acc:
            return k
    return pares[-1][0]


def main():
    mot = [(k, v[0]) for k, v in MOTIVOS.items()]
    with open(AQUI / "contatos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["contato", "canal", "mensagem", "motivo_real", "resolvido_no_bot", "csat", "minutos_ate_resolver"])
        for i in range(1, 12001):
            m = sorteio(mot)
            peso, p_res, csat_m, frases = MOTIVOS[m]
            canal = sorteio(CANAIS)
            p = p_res * (0.92 if canal == "URA" else 1.0)
            bot = random.random() < p
            texto = random.choice(RUIDO) + random.choice(frases)
            if random.random() < 0.08:                       # mensagens confusas: sem palavra-chave útil
                texto = random.choice(["preciso de ajuda", "oi", "falar com atendente", "ajuda"])
            base = csat_m if bot else csat_m - 0.6 + (0.5 if canal == "WhatsApp" else 0)
            csat = max(1, min(5, round(random.gauss(base, 0.9)))) if random.random() < 0.55 else ""
            minutos = round(random.uniform(1, 6) if bot else random.uniform(12, 55), 1)
            w.writerow([f"C{i:05d}", canal, texto, m, int(bot), csat, minutos])
    print("12000 contatos -> contatos.csv")


if __name__ == "__main__":
    main()
