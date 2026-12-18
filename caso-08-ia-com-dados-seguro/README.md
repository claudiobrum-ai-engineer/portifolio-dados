# Case 08: IA conversando com os dados da empresa, sem risco

## A dor
"Quero perguntar para a IA quanto vendemos no mês." Ótima ideia, até alguém perguntar: *e se ela apagar uma tabela? e se ela mostrar o CPF dos clientes?* Sem uma camada de proteção, ligar um assistente direto no banco é um risco que o time de segurança (com razão) não aceita.

## O que eu fiz
Montei uma **camada de segurança** entre a IA e o banco, no mesmo espírito da arquitetura que uso com assistentes de IA e data warehouse (conta somente leitura e acesso autenticado):

![Arquitetura](arquitetura.png)

| Barreira | O que faz |
|---|---|
| Validador de SQL | Só `SELECT`, um comando por vez; bloqueia `DROP`, `ATTACH`, `PRAGMA`, comandos escondidos em comentário etc. |
| Views liberadas | A IA só enxerga `v_clientes` e `v_pedidos`, que não têm nome, CPF nem e-mail. As tabelas reais ficam fora do alcance. |
| Limites | `LIMIT` forçado e tempo máximo de execução. |
| Conexão somente leitura | Última barreira: mesmo que as outras falhassem, o banco recusa qualquer escrita. |

## Prova de que funciona
`teste_seguranca.py` roda **6 consultas legítimas** (que precisam passar) e **16 ataques** (que precisam ser barrados), e confirma que os dados continuam intactos. Durante o desenvolvimento, esses testes encontraram dois furos reais (um truque com `WITH` usando o nome de uma tabela real, e um bug em que a consulta era executada na versão "limpa" do texto); ambos foram corrigidos e viraram casos de teste.

```bash
python teste_seguranca.py        # cria demo.db fictício e roda a bateria
python desenhar_arquitetura.py   # gera o diagrama
```

## O que você ganha
Perguntas em português para a base de dados, com a tranquilidade de quem responde por segurança e LGPD.

> Este é um **exemplo mínimo e didático** (SQLite). Em um projeto real, a mesma ideia é aplicada no seu banco (por exemplo BigQuery), com conta de serviço somente leitura, views por área e, se for o caso, um servidor MCP expondo essas "ferramentas" ao assistente. Nenhuma camada substitui revisão de segurança da sua empresa.
