# Portfólio de dados: 3 cases práticos

Três projetos pequenos que mostram o que eu entrego no dia a dia: **planilha/dashboard**, **SQL + análise em Python** e **limpeza de dados com teste automatizado**.

> **Todos os dados são fictícios**, gerados por scripts neste repositório (com semente fixa, então o resultado é reproduzível). Nada aqui vem de cliente real.

| Case | O que mostra | Ferramentas |
|---|---|---|
| [01 · Planilha financeira com dashboard](caso-01-planilha-financeira) | Controle de receitas e despesas com seletor de mês, KPIs e gráficos que se atualizam sozinhos | Excel / Google Sheets, fórmulas (SUMIFS), validação de dados |
| [02 · Vendas: SQL + Python](caso-02-vendas-sql-python) | Consultas analíticas (janela, agregações) sobre um banco de loja online e gráficos prontos para apresentar | SQL (SQLite), Python, pandas, matplotlib |
| [03 · Limpeza de dados](caso-03-limpeza-de-dados) | Base de clientes bagunçada (datas, telefones, UFs, duplicatas) limpa e **validada contra um gabarito** | Python, pandas, regex |

## Como rodar

```bash
pip install -r requirements.txt

# Case 1
cd caso-01-planilha-financeira && python gerar_planilha.py

# Case 2
cd caso-02-vendas-sql-python && python gerar_dados.py && python analise.py

# Case 3
cd caso-03-limpeza-de-dados && python gerar_bagunca.py && python limpar.py && python teste_limpeza.py
```

## Contato

Precisa de algo parecido (dashboard, planilha, consultas SQL, automação ou limpeza de base)? Fale comigo pela Workana ou pelo 99Freelas.
