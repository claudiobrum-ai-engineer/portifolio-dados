![Capa](capa.png)

# Portfólio de dados: 8 cases para problemas que toda empresa tem

Oi! Eu sou o Claudio. Trabalho com **dados, dashboards e IA** e gosto de resolver o tipo de problema que trava o dia a dia: relatório que ninguém confia, planilha que ninguém entende, prazo que ninguém acompanha, bot que atrapalha mais do que ajuda.

Cada case abaixo começa pela **dor** (o que acontece na empresa), mostra **o que eu fiz** e termina no **que você ganha**. Tem imagem, tem código que roda e, quando faz sentido, tem teste automático provando que funciona.

> **Todos os dados são fictícios**, gerados por scripts deste repositório (com semente fixa, então o resultado se reproduz). Os problemas, porém, são do tipo que eu enfrento no trabalho com dados em empresas de médio e grande porte.

## Os cases

| # | Case | A dor que resolve | Ferramentas |
|---|---|---|---|
| 01 | [Planilha financeira com dashboard](caso-01-planilha-financeira) | "Não sei para onde meu dinheiro vai" | Excel/Sheets, SUMIFS, validação de dados |
| 02 | [Vendas: SQL + Python](caso-02-vendas-sql-python) | "Quais produtos e canais realmente dão resultado?" | SQL, Python, pandas, matplotlib |
| 03 | [Limpeza de dados](caso-03-limpeza-de-dados) | "Minha base de clientes está uma bagunça" | Python, pandas, regex, teste vs. gabarito |
| 04 | [Catálogo de métricas](caso-04-catalogo-de-metricas) | "Cada área tem um número diferente para a mesma coisa" | Python, SQL, governança de dados |
| 05 | [SLA de demandas](caso-05-sla-de-demandas) | "Ninguém sabe o que está atrasado no time" | Python, pandas, gestão de demandas |
| 06 | [Atendimento omnichannel](caso-06-atendimento-omnichannel) | "O que vale automatizar no atendimento?" | Python, text analytics, CSAT |
| 07 | [Funil comercial e comissão](caso-07-funil-comercial-comissao) | "Todo fim de mês é briga de meta e comissão" | Python, pandas, regras de negócio testadas |
| 08 | [IA com dados, com segurança](caso-08-ia-com-dados-seguro) | "Quero a IA nos meus dados, mas e a segurança?" | SQL, Python, arquitetura de IA |

## Como rodar tudo

```bash
pip install -r requirements.txt

(cd caso-01-planilha-financeira && python gerar_planilha.py)
(cd caso-02-vendas-sql-python && python gerar_dados.py && python analise.py)
(cd caso-03-limpeza-de-dados && python gerar_bagunca.py && python limpar.py && python teste_limpeza.py)
(cd caso-04-catalogo-de-metricas && python gerar_pedidos.py && python consolidar.py && python teste_consolidacao.py && python validar_sql.py)
(cd caso-05-sla-de-demandas && python gerar_demandas.py && python analise_sla.py)
(cd caso-06-atendimento-omnichannel && python gerar_contatos.py && python analise.py)
(cd caso-07-funil-comercial-comissao && python gerar_vendas.py && python funil_e_comissao.py && python teste_comissao.py)
(cd caso-08-ia-com-dados-seguro && python teste_seguranca.py && python desenhar_arquitetura.py)
```

## Vamos conversar?

Se você se reconheceu em alguma dessas dores, me chama. Começo com um projeto pequeno e bem definido, entrego em partes e você acompanha cada etapa.

- LinkedIn: [linkedin.com/in/claudiobrumbarreira](https://www.linkedin.com/in/claudiobrumbarreira)
- Workana: procure por **Claudio Brum**
