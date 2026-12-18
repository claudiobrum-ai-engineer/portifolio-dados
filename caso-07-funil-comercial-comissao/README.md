# Case 07: Funil comercial, metas e comissão

## A dor
O time de vendas fecha o mês e começa a briga: *quanto cada um vendeu? bateu a meta? quanto é a comissão?* Os números vivem em planilhas diferentes, a regra de comissão é calculada "de cabeça", e ninguém enxerga **em que etapa os negócios estão se perdendo** nem **de que origem vêm os melhores clientes**.

## O que eu fiz
Com 1.812 oportunidades fictícias de 8 vendedores em 2026:
- **Funil por etapa** (lead, oportunidade, proposta, fechado) com a conversão entre cada etapa.
- **Conversão por origem do lead** (indicação, site, evento, prospecção ativa).
- **Metas e comissão por faixas** (abaixo de 70% da meta: 0%; 70-99%: 1%; 100-119%: 2%; 120% ou mais: 3%), mês a mês e por vendedor, **incluindo os meses sem nenhuma venda** (um erro clássico que infla a média).
- Um **teste automático** para os limites das faixas (69,9% vs 70%, 119,9% vs 120%...), porque é nos limites que o dinheiro erra.

![Funil](funil.png)
![Atingimento de meta](atingimento_meta.png)

## O que os dados contam
- **Indicação converte quase 4x mais que prospecção ativa** (18% contra 5%): vale investir em programa de indicação.
- Só dois vendedores batem a meta na média, enquanto três ficam abaixo de 70%: pede conversa de apoio, não só cobrança.
- Detalhes em `resumo.md` e a base de comissões mês a mês em `comissoes_2026.csv`.

## O que você ganha
Fechamento de mês sem discussão (a regra está escrita e testada), e um funil que mostra onde focar.

## Rodar
```bash
python gerar_vendas.py && python funil_e_comissao.py && python teste_comissao.py
```
