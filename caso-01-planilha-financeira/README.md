# Case 01: Planilha financeira com dashboard

Planilha de controle financeiro pessoal/pequeno negócio com dados **fictícios** (2026).

![Prévia do dashboard](previa_dashboard.png)

## O que tem
- **Dashboard:** escolha o mês na célula azul e receitas, despesas, saldo, % poupado, tabela por categoria e gráficos atualizam sozinhos.
- **Lançamentos:** onde você digita (data, descrição, tipo, categoria, valor, forma). Tipo e categoria têm lista suspensa, o que evita erro de digitação.
- **Categorias:** edite a lista e tudo se adapta.
- **Resumo:** visão de 12 meses (receitas, despesas, saldo).
- **Como usar:** instruções de uso na primeira aba.

## Como foi feito
Fórmulas `SUMIFS` + `EDATE` (sem macros, funciona no Excel e no Google Sheets). O arquivo é gerado por `gerar_planilha.py` com openpyxl; as fórmulas foram recalculadas no LibreOffice e conferidas sem erros.

Arquivo pronto: `controle_financeiro_exemplo.xlsx`.
