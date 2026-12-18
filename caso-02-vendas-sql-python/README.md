# Case 02: Vendas de uma loja online (SQL + Python)

Banco SQLite **fictício** (420 clientes, 24 produtos, 3.600 pedidos em 2026) analisado com SQL e Python.

## Perguntas respondidas (`consultas.sql`)
1. **Receita mensal** e variação contra o mês anterior (função de janela `LAG`).
2. **Top 10 produtos** por receita, com margem.
3. **Ticket médio por canal** de venda.
4. **Recorrência:** quantos clientes compraram 1, 2 ou 3+ vezes.

Regra de negócio: receita conta só pedidos com status `entregue`, já descontando o desconto de cada item.

## Resultados
Veja `resultados.md` (tabelas) e os gráficos:

![Receita mensal](receita_mensal.png)
![Top produtos](top_produtos.png)
![Ticket por canal](ticket_por_canal.png)

Leitura: novembro (Black Friday) e dezembro puxam a receita (+41% sobre outubro); o ticket médio é parecido entre canais, então a diferença de faturamento vem do **volume** (Site e Marketplace).

## Rodar
```bash
python gerar_dados.py   # cria vendas.db
python analise.py       # roda as consultas e gera gráficos + resultados.md
```
