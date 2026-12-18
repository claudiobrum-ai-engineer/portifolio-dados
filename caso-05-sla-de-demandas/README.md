# Case 05: SLA de demandas do time de dados

## A dor
O time de dados recebe pedido por todo lado (e-mail, WhatsApp, corredor) e ninguém sabe ao certo **o que está atrasado, com quem, e por quê**. A diretoria pergunta "por que o dashboard ainda não saiu?" e a resposta é uma planilha desatualizada.

## O que eu fiz
Peguei uma base de chamados no estilo Jira (900 chamados em 2026, fictícios) e montei as três respostas que a gestão quer:
- **Estamos cumprindo o prazo?** Aderência ao SLA por mês, antes e depois de um processo novo (campos obrigatórios, triagem semanal e painel de SLA).
- **Onde está o gargalo?** Aderência por prioridade e por tipo de demanda.
- **O que está parado agora?** Backlog aberto por squad, separando o que já estourou o prazo.

![Aderência ao SLA](sla_mensal.png)
![Backlog por squad](backlog_por_squad.png)

## O que os dados contam
- A aderência sobe de **42% para 57%** depois do processo novo, o que mostra que organizar a fila já ajuda.
- **Dashboard novo** é o tipo que mais estoura (cerca de 1 em cada 4 entregue no prazo): o SLA de 72 horas não faz sentido para algo que leva dias. A recomendação é dar a esse tipo um prazo próprio, em vez de punir o time.
- Os números exatos estão em `resumo_sla.md`.

## O que você ganha
Um painel que responde "como estamos?" sem reunião, e um jeito honesto de conversar sobre prazo: com dado, não com sensação.

## Rodar
```bash
python gerar_demandas.py && python analise_sla.py
```

> O processo "antes e depois" é simulado para ilustrar a análise; o efeito real de qualquer mudança de processo deve ser medido nos dados reais do time.
