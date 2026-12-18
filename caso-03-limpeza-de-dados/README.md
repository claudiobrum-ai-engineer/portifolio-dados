# Case 03: Limpeza de uma base de clientes

Problema comum: uma planilha de clientes exportada de vários sistemas, cheia de inconsistências. Aqui os dados são **fictícios**, bagunçados de propósito por `gerar_bagunca.py`.

## Problemas tratados
- Nomes em CAIXA ALTA/baixa e com espaços sobrando
- E-mails com maiúsculas, espaços ou sem `@` (inválidos viram vazio)
- Telefones em vários formatos, padronizados para `(DD) 9XXXX-XXXX`
- Estados escritos de várias formas (`SP`, `São Paulo`, `s.p.`) → sigla
- Datas em 4 formatos diferentes → `AAAA-MM-DD`
- Valores como `R$ 1.234,56`, `1234.56`, `1.234,56` → número
- Linhas em branco e **duplicatas** (mesmo e-mail; fica o cadastro mais recente)

## Resultado (`relatorio_limpeza.md`)
287 linhas lidas → 9 em branco e 18 duplicatas removidas → **260 linhas limpas**.

## Prova de que funciona
`teste_limpeza.py` compara o resultado com o gabarito (a base original antes de ser bagunçada) e confirma que as 260 linhas × 6 colunas são idênticas. Qualquer diferença faz o teste falhar.

```bash
python gerar_bagunca.py && python limpar.py && python teste_limpeza.py
```
