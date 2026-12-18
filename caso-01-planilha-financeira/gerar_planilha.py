"""Gera a planilha de controle financeiro (dados FICTÍCIOS) com dashboard dinâmico.

Uso:  python gerar_planilha.py
Saída: controle_financeiro_exemplo.xlsx

A planilha usa só fórmulas nativas (SUMIFS, EDATE) e listas suspensas, então
funciona igual no Excel e no Google Sheets, sem macros.
"""
import random
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.properties import PageSetupProperties

random.seed(7)
ANO = 2026
SAIDA = Path(__file__).parent / "controle_financeiro_exemplo.xlsx"

AZUL = "257DE0"
LARANJA = "F47230"
CINZA_TEXTO = "666666"
CINZA_FUNDO = "F3F5F8"
MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]

RECEITAS = ["Salário", "Freelance", "Outras receitas"]
DESPESAS = ["Moradia", "Alimentação", "Transporte", "Saúde", "Lazer", "Educação", "Assinaturas", "Outros"]
FORMAS = ["Pix", "Débito", "Crédito", "Dinheiro", "Boleto"]

FMT_REAL = '"R$" #,##0.00'
LANC = "'Lançamentos'"  # nome da aba entre aspas para usar nas fórmulas
LIN_FIM = 2000          # as fórmulas enxergam até a linha 2000: pode lançar à vontade


def gerar_lancamentos():
    """Cria ~400 lançamentos fictícios com padrão realista de um ano."""
    linhas = []

    def add(m, dia, desc, tipo, cat, valor, forma):
        if m == 12 and dia > 15:  # o ano "termina" em 15/12
            return
        linhas.append((date(ANO, m, dia), desc, tipo, cat, round(valor, 2), forma))

    for m in range(1, 13):
        add(m, 5, "Salário", "Receita", "Salário", 5200, "Pix")
        for _ in range(random.choice([0, 1, 1, 2])):
            add(m, random.randint(8, 27), "Projeto freelance", "Receita", "Freelance",
                random.uniform(300, 1200), "Pix")
        if m in (6, 12):
            add(m, 20, "Restituição / bônus", "Receita", "Outras receitas", random.uniform(400, 900), "Pix")

        add(m, 10, "Aluguel", "Despesa", "Moradia", 1450, "Boleto")
        add(m, 10, "Condomínio", "Despesa", "Moradia", 380, "Boleto")
        add(m, 12, "Internet", "Despesa", "Moradia", 99.9, "Débito")
        add(m, 15, "Energia elétrica", "Despesa", "Moradia", random.uniform(120, 210), "Boleto")

        for _ in range(random.randint(5, 8)):
            add(m, random.randint(1, 28), "Supermercado", "Despesa", "Alimentação",
                random.uniform(60, 320), random.choice(["Débito", "Crédito"]))
        for _ in range(random.randint(3, 5)):
            add(m, random.randint(1, 28), "Restaurante / delivery", "Despesa", "Alimentação",
                random.uniform(30, 110), random.choice(["Crédito", "Pix"]))

        for _ in range(random.randint(2, 4)):
            add(m, random.randint(1, 28), "Combustível", "Despesa", "Transporte",
                random.uniform(100, 220), random.choice(["Débito", "Crédito"]))
        for _ in range(random.randint(3, 6)):
            add(m, random.randint(1, 28), "App de transporte", "Despesa", "Transporte",
                random.uniform(15, 45), "Crédito")

        add(m, 8, "Plano de saúde", "Despesa", "Saúde", 410, "Boleto")
        for _ in range(random.randint(1, 2)):
            add(m, random.randint(1, 28), "Farmácia", "Despesa", "Saúde", random.uniform(25, 140), "Débito")

        for _ in range(random.randint(2, 4)):
            add(m, random.randint(1, 28), random.choice(["Cinema", "Bar com amigos", "Show", "Passeio"]),
                "Despesa", "Lazer", random.uniform(40, 260), random.choice(["Crédito", "Pix", "Dinheiro"]))

        add(m, 20, "Curso online", "Despesa", "Educação", 189, "Crédito")
        add(m, 3, "Streaming de vídeo", "Despesa", "Assinaturas", 39.9, "Crédito")
        add(m, 3, "Streaming de música", "Despesa", "Assinaturas", 21.9, "Crédito")
        add(m, 4, "Armazenamento em nuvem", "Despesa", "Assinaturas", 14.9, "Crédito")

        for _ in range(random.randint(1, 3)):
            add(m, random.randint(1, 28), random.choice(["Presente", "Manutenção casa", "Taxa diversa"]),
                "Despesa", "Outros", random.uniform(30, 200), random.choice(["Pix", "Crédito"]))

    linhas.sort(key=lambda x: x[0])
    return linhas


def estilo_cabecalho(ws, linha, colunas, inicio=1):
    borda = Side(style="thin", color="D0D5DD")
    for c in range(inicio, inicio + colunas):
        cel = ws.cell(row=linha, column=c)
        cel.font = Font(bold=True, color="FFFFFF")
        cel.fill = PatternFill("solid", fgColor=AZUL)
        cel.alignment = Alignment(horizontal="center", vertical="center")
        cel.border = Border(bottom=borda)


def criar_categorias(wb):
    ws = wb.create_sheet("Categorias")
    ws.append(["Categoria", "Tipo"])
    for c in RECEITAS:
        ws.append([c, "Receita"])
    for c in DESPESAS:
        ws.append([c, "Despesa"])
    estilo_cabecalho(ws, 1, 2)
    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 12
    ws["D1"] = "Para criar uma categoria nova: escreva no fim desta lista (coluna A)."
    ws["D1"].font = Font(italic=True, color=CINZA_TEXTO)
    return ws


def criar_lancamentos(wb, linhas):
    ws = wb.active
    ws.title = "Lançamentos"
    ws.append(["Data", "Descrição", "Tipo", "Categoria", "Valor", "Forma de pagamento"])
    estilo_cabecalho(ws, 1, 6)
    for lin in linhas:
        ws.append(list(lin))
    for r in range(2, LIN_FIM + 1):
        ws.cell(row=r, column=1).number_format = "dd/mm/yyyy"
        ws.cell(row=r, column=5).number_format = FMT_REAL
    for col, larg in zip("ABCDEF", (13, 30, 11, 18, 14, 20)):
        ws.column_dimensions[col].width = larg
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:F{len(linhas) + 1}"

    dv_tipo = DataValidation(type="list", formula1='"Receita,Despesa"', allow_blank=True)
    dv_cat = DataValidation(type="list", formula1="=Categorias!$A$2:$A$30", allow_blank=True)
    dv_forma = DataValidation(type="list", formula1='"' + ",".join(FORMAS) + '"', allow_blank=True)
    for dv, col in ((dv_tipo, "C"), (dv_cat, "D"), (dv_forma, "F")):
        dv.error = "Escolha um valor da lista."
        dv.errorTitle = "Valor inválido"
        ws.add_data_validation(dv)
        dv.add(f"{col}2:{col}{LIN_FIM}")
    return ws


def soma_mes(tipo, mes_ref, categoria=None):
    """Monta o SUMIFS de um tipo (e categoria) dentro do mês de `mes_ref`."""
    cat = f',{LANC}!$D$2:$D${LIN_FIM},{categoria}' if categoria else ""
    return (
        f'=SUMIFS({LANC}!$E$2:$E${LIN_FIM},{LANC}!$C$2:$C${LIN_FIM},"{tipo}"{cat},'
        f'{LANC}!$A$2:$A${LIN_FIM},">="&{mes_ref},{LANC}!$A$2:$A${LIN_FIM},"<"&EDATE({mes_ref},1))'
    )


def criar_resumo(wb):
    ws = wb.create_sheet("Resumo")
    ws.append(["Mês", "Receitas", "Despesas", "Saldo", "% poupado", "Rótulo"])
    estilo_cabecalho(ws, 1, 6)
    for m in range(1, 13):
        r = m + 1
        ws.cell(row=r, column=1, value=date(ANO, m, 1)).number_format = "mmm/yyyy"
        ws.cell(row=r, column=2, value=soma_mes("Receita", f"$A{r}")).number_format = FMT_REAL
        ws.cell(row=r, column=3, value=soma_mes("Despesa", f"$A{r}")).number_format = FMT_REAL
        ws.cell(row=r, column=4, value=f"=B{r}-C{r}").number_format = FMT_REAL
        ws.cell(row=r, column=5, value=f'=IF(B{r}=0,"",D{r}/B{r})').number_format = "0%"
        ws.cell(row=r, column=6, value=MESES[m - 1])
    ws["A14"] = "Total"
    for col in "BCD":
        ws[f"{col}14"] = f"=SUM({col}2:{col}13)"
        ws[f"{col}14"].number_format = FMT_REAL
    for cel in ("A14", "B14", "C14", "D14"):
        ws[cel].font = Font(bold=True)
    for col, larg in zip("ABCDEF", (13, 16, 16, 16, 12, 9)):
        ws.column_dimensions[col].width = larg
    return ws


def criar_dashboard(wb):
    ws = wb.create_sheet("Dashboard", 0)
    ws.sheet_view.showGridLines = False
    ws["B2"] = "Controle financeiro: dashboard"
    ws["B2"].font = Font(size=18, bold=True, color="191919")
    ws["B3"] = "Dados fictícios de exemplo. Escolha o mês na célula azul e tudo se atualiza."
    ws["B3"].font = Font(italic=True, color=CINZA_TEXTO)

    ws["B5"] = "Mês selecionado"
    ws["B5"].font = Font(bold=True)
    ws["C5"] = date(ANO, 11, 1)
    ws["C5"].number_format = "mmm/yyyy"
    ws["C5"].fill = PatternFill("solid", fgColor="DCEBFB")
    ws["C5"].font = Font(bold=True, color=AZUL)
    ws["C5"].alignment = Alignment(horizontal="center")
    dv = DataValidation(type="list", formula1="=Resumo!$A$2:$A$13", allow_blank=False)
    ws.add_data_validation(dv)
    dv.add("C5")

    rotulos = ["Receitas", "Despesas", "Saldo", "% poupado"]
    for i, rot in enumerate(rotulos):
        cel = ws.cell(row=7, column=2 + i, value=rot)
        cel.font = Font(color=CINZA_TEXTO, size=10)
        cel.fill = PatternFill("solid", fgColor=CINZA_FUNDO)
        cel.alignment = Alignment(horizontal="center")
    ws["B8"] = soma_mes("Receita", "$C$5")
    ws["C8"] = soma_mes("Despesa", "$C$5")
    ws["D8"] = "=B8-C8"
    ws["E8"] = '=IF(B8=0,0,D8/B8)'
    for col in "BCD":
        ws[f"{col}8"].number_format = FMT_REAL
    ws["E8"].number_format = "0%"
    for col in "BCDE":
        ws[f"{col}8"].font = Font(size=14, bold=True)
        ws[f"{col}8"].alignment = Alignment(horizontal="center")
        ws[f"{col}8"].fill = PatternFill("solid", fgColor=CINZA_FUNDO)

    ws["B11"], ws["C11"], ws["D11"] = "Categoria", "Gasto no mês", "% do total"
    estilo_cabecalho(ws, 11, 3, inicio=2)
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    primeira = 12
    for i, _ in enumerate(DESPESAS):
        r = primeira + i
        ws[f"B{r}"] = f"=Categorias!A{5 + i}"  # despesas começam na linha 5 da aba Categorias
        ws[f"C{r}"] = soma_mes("Despesa", "$C$5", categoria=f"$B{r}")
        ws[f"C{r}"].number_format = FMT_REAL
        ws[f"D{r}"] = f"=IF($C${primeira + len(DESPESAS)}=0,0,C{r}/$C${primeira + len(DESPESAS)})"
        ws[f"D{r}"].number_format = "0%"
    ultima = primeira + len(DESPESAS) - 1
    tot = ultima + 1
    ws[f"B{tot}"] = "Total"
    ws[f"C{tot}"] = f"=SUM(C{primeira}:C{ultima})"
    ws[f"C{tot}"].number_format = FMT_REAL
    for cel in (f"B{tot}", f"C{tot}"):
        ws[cel].font = Font(bold=True)

    for col, larg in zip("ABCDE", (3, 22, 18, 18, 14)):
        ws.column_dimensions[col].width = larg

    # Gráfico 1: despesas por categoria no mês selecionado
    g1 = BarChart()
    g1.type = "bar"
    g1.style = 10
    g1.title = "Despesas por categoria (mês selecionado)"
    g1.add_data(Reference(ws, min_col=3, min_row=primeira, max_row=ultima), titles_from_data=False)
    g1.set_categories(Reference(ws, min_col=2, min_row=primeira, max_row=ultima))
    g1.legend = None
    g1.series[0].graphicalProperties.solidFill = AZUL
    g1.series[0].graphicalProperties.line.solidFill = AZUL
    g1.gapWidth = 60
    g1.y_axis.number_format = '#,##0'
    g1.y_axis.majorGridlines.spPr = None
    g1.x_axis.scaling.orientation = "maxMin"
    g1.x_axis.delete = False
    g1.y_axis.delete = False
    g1.height, g1.width = 8.5, 16
    ws.add_chart(g1, "G3")

    # Gráfico 2: receitas x despesas por mês
    res = wb["Resumo"]
    g2 = BarChart()
    g2.type = "col"
    g2.style = 10
    g2.title = "Receitas x despesas por mês"
    g2.add_data(Reference(res, min_col=2, max_col=3, min_row=1, max_row=13), titles_from_data=True)
    g2.set_categories(Reference(res, min_col=6, min_row=2, max_row=13))
    g2.series[0].graphicalProperties.solidFill = AZUL
    g2.series[0].graphicalProperties.line.solidFill = AZUL
    g2.series[1].graphicalProperties.solidFill = LARANJA
    g2.series[1].graphicalProperties.line.solidFill = LARANJA
    g2.gapWidth = 80
    g2.legend.position = "b"
    g2.y_axis.number_format = '#,##0'
    g2.x_axis.delete = False
    g2.y_axis.delete = False
    g2.height, g2.width = 8.5, 16
    ws.add_chart(g2, "G21")
    return ws


def criar_leia_me(wb):
    ws = wb.create_sheet("Como usar")
    linhas = [
        "COMO USAR ESTA PLANILHA",
        "",
        "1. Lance cada receita ou despesa na aba 'Lançamentos' (uma linha por movimento).",
        "2. Tipo, categoria e forma de pagamento têm lista suspensa: é só escolher.",
        "3. Na aba 'Dashboard', escolha o mês na célula azul. Os números e gráficos se atualizam sozinhos.",
        "4. Para criar uma categoria nova, escreva no fim da lista na aba 'Categorias'.",
        "5. As fórmulas leem até a linha 2000 de 'Lançamentos', então não precisa mexer nelas.",
        "",
        "Todos os dados desta versão são fictícios, criados só para demonstração.",
    ]
    for i, t in enumerate(linhas, start=1):
        ws.cell(row=i, column=1, value=t)
    ws["A1"].font = Font(bold=True, size=14)
    ws.column_dimensions["A"].width = 100
    ws.sheet_view.showGridLines = False


def main():
    wb = Workbook()
    linhas = gerar_lancamentos()
    criar_lancamentos(wb, linhas)
    criar_categorias(wb)
    criar_resumo(wb)
    criar_dashboard(wb)
    criar_leia_me(wb)
    wb.move_sheet("Como usar", offset=-(len(wb.sheetnames) - 1))
    wb.move_sheet("Dashboard", offset=-(wb.sheetnames.index("Dashboard") - 1))
    wb.active = wb.sheetnames.index("Dashboard")
    wb.save(SAIDA)
    print(f"{len(linhas)} lançamentos -> {SAIDA.name}  (abas: {wb.sheetnames})")


if __name__ == "__main__":
    main()
