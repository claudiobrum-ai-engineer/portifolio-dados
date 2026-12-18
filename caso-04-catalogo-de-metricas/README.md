# Case 04: Catálogo de métricas (adeus, "cada área tem um número diferente")

## A dor
Compras pede "Lead time de fornecedor", o Financeiro pede "Prazo médio de entrega" e a Diretoria pede "Tempo médio de entrega do fornec.". São **o mesmo número com três nomes**, e cada pedido vira um relatório novo, com um SQL diferente, dando um resultado diferente. Resultado: retrabalho e reunião para discutir "qual número está certo".

## O que eu fiz
1. **Juntei os pedidos repetidos.** Um script lê a lista de indicadores solicitados, normaliza (acentos, abreviações como *Qtd*, *NF*, *PO*, *Tx*, sinônimos do jargão de Compras) e agrupa o que é o mesmo conceito.
2. **Só junto automático o que tenho certeza.** O que fica "na dúvida" vai para uma lista de revisão humana (`revisao_humana.csv`), porque juntar duas métricas diferentes é pior do que deixá-las separadas.
3. **Dei a cada métrica aprovada UM SQL oficial** e rodei 9 deles sobre uma base de pedidos de compra para provar que a definição funciona (`catalogo_sql_validado.csv`).

![Antes e depois](antes_depois.png)
![Métricas mais pedidas](metricas_mais_pedidas.png)

## Resultado (dados fictícios)
- 89 pedidos de indicador viraram **40 métricas candidatas** (a base tem 30 métricas reais por trás).
- **Zero métricas diferentes misturadas** (testado contra um gabarito que o script nunca vê) e cerca de 79% dos pares realmente iguais já unidos sozinhos. O resto está na fila de revisão humana, que é onde um especialista de negócio precisa mesmo decidir.

## O que você ganha
Uma lista enxuta do que realmente precisa ser construído, um nome e uma definição por métrica, e um SQL único para cada uma. Menos relatório duplicado, menos discussão de número.

## Rodar
```bash
python gerar_pedidos.py       # cria os pedidos fictícios + gabarito
python consolidar.py          # agrupa e gera catálogo, revisão e gráficos
python teste_consolidacao.py  # confere que nada diferente foi misturado
python validar_sql.py         # roda os SQLs oficiais
```

> Os pedidos são gerados a partir de uma lista de métricas inventada para este exemplo. A consolidação real sempre pede validação de quem conhece o negócio, por isso o passo de revisão humana existe.
