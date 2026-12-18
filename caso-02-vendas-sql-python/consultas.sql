-- Consultas da análise de vendas (SQLite).
-- Cada bloco começa com "-- name: <nome>" e é executado pelo analise.py.
-- Regra de negócio: só pedidos com status 'entregue' contam como receita.
-- Receita do item = quantidade * preço unitário * (1 - desconto).

-- name: receita_mensal
-- Receita, pedidos e variação percentual contra o mês anterior.
WITH vendas AS (
    SELECT strftime('%Y-%m', p.data)                              AS mes,
           SUM(i.quantidade * i.preco_unit * (1 - i.desconto))    AS receita,
           COUNT(DISTINCT p.id)                                   AS pedidos
    FROM pedidos p
    JOIN itens_pedido i ON i.pedido_id = p.id
    WHERE p.status = 'entregue'
    GROUP BY mes
)
SELECT mes,
       ROUND(receita, 2) AS receita,
       pedidos,
       ROUND(100.0 * (receita - LAG(receita) OVER (ORDER BY mes))
                   / LAG(receita) OVER (ORDER BY mes), 1) AS var_pct
FROM vendas
ORDER BY mes;

-- name: top_produtos
-- Os 10 produtos que mais faturam, com unidades e margem.
SELECT pr.nome,
       pr.categoria,
       SUM(i.quantidade) AS unidades,
       ROUND(SUM(i.quantidade * i.preco_unit * (1 - i.desconto)), 2) AS receita,
       ROUND(100.0 * (SUM(i.quantidade * i.preco_unit * (1 - i.desconto)) - SUM(i.quantidade * pr.custo))
                   / SUM(i.quantidade * i.preco_unit * (1 - i.desconto)), 1) AS margem_pct
FROM itens_pedido i
JOIN pedidos  p  ON p.id  = i.pedido_id
JOIN produtos pr ON pr.id = i.produto_id
WHERE p.status = 'entregue'
GROUP BY pr.id
ORDER BY receita DESC
LIMIT 10;

-- name: ticket_por_canal
-- Ticket médio por pedido (e não por item) em cada canal de venda.
WITH por_pedido AS (
    SELECT p.id, p.canal,
           SUM(i.quantidade * i.preco_unit * (1 - i.desconto)) AS valor
    FROM pedidos p
    JOIN itens_pedido i ON i.pedido_id = p.id
    WHERE p.status = 'entregue'
    GROUP BY p.id
)
SELECT canal,
       COUNT(*)                 AS pedidos,
       ROUND(AVG(valor), 2)     AS ticket_medio,
       ROUND(SUM(valor), 2)     AS receita
FROM por_pedido
GROUP BY canal
ORDER BY ticket_medio DESC;

-- name: recorrencia
-- Quantos clientes compraram 1, 2 ou 3+ vezes (pedidos entregues).
WITH pedidos_cliente AS (
    SELECT cliente_id, COUNT(*) AS n
    FROM pedidos
    WHERE status = 'entregue'
    GROUP BY cliente_id
)
SELECT CASE WHEN n = 1 THEN '1 pedido'
            WHEN n = 2 THEN '2 pedidos'
            ELSE '3 ou mais' END                                   AS faixa,
       COUNT(*)                                                    AS clientes,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)          AS pct_clientes
FROM pedidos_cliente
GROUP BY faixa
ORDER BY MIN(n);
