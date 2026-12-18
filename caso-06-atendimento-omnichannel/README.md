# Case 06: Atendimento omnichannel (onde o bot ajuda e onde só atrapalha)

## A dor
A empresa tem URA, bot e WhatsApp, e todo mundo quer "automatizar mais". Mas **automatizar o quê?** Colocar o bot para resolver cancelamento, por exemplo, costuma irritar o cliente e custar a venda. Sem dado, a decisão vira palpite.

## O que eu fiz
Analisei 12 mil contatos fictícios (URA, bot do app e WhatsApp) respondendo duas perguntas:
1. **Quanto o bot resolve sozinho, por motivo de contato?** (taxa de contenção, nota de satisfação e horas humanas gastas no que o bot não resolveu)
2. **Dá para entender o motivo só lendo a mensagem do cliente?** Montei um classificador simples por palavras-chave e medi contra o motivo real.

![Contenção por motivo](contencao_por_motivo.png)
![Oportunidades de automação](oportunidades_automacao.png)

## O que os dados contam
- Segunda via de fatura e status de pedido já são resolvidos pelo bot na grande maioria das vezes.
- **Suporte técnico, cancelamento e dúvida na fatura** concentram as horas do time humano, e são o melhor lugar para investir.
- **Cancelamento quase não é resolvido pelo bot (e a nota do cliente é a pior)**: aqui a oportunidade não é automatizar, e sim treinar o time para reter.
- Quando o bot resolve, a nota média do cliente é maior (4,1 contra 3,2).

## O que você ganha
Uma lista priorizada do que automatizar primeiro, com o impacto em horas, e a clareza do que **não** automatizar.

## Rodar
```bash
python gerar_contatos.py && python analise.py
```

> As mensagens fictícias são geradas por modelos de frase, por isso o classificador acerta muito (97%). Com mensagens reais, escritas de mil jeitos, a taxa será menor; o caminho é começar simples, medir e evoluir (por exemplo, com um modelo de linguagem).
