from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from database.conexao import conectar, inicializar_banco

OUT = Path(__file__).resolve().parent.parent / "outputs"
OUT.mkdir(exist_ok=True)

def salvar_op_e_gerar_pdf(campos, itens):
    inicializar_banco()
    with conectar() as con:
        cur = con.execute("""
            INSERT INTO ordens_producao
            (numero_op, cliente, referencia, solicitante, data_solicitacao, data_entrega)
            VALUES ((SELECT COALESCE(MAX(numero_op), 0) + 1 FROM ordens_producao),
                    ?, ?, ?, ?, ?)
        """, (campos["cliente"], campos["referencia"],
              campos["solicitante"], campos["data_solicitacao"], campos["data_entrega"]))
        ordem_id = cur.lastrowid
        numero = con.execute("SELECT numero_op FROM ordens_producao WHERE id=?", (ordem_id,)).fetchone()[0]
        for _, item in itens.iterrows():
            con.execute("INSERT INTO itens_op (ordem_id, modelo, quantidade) VALUES (?, ?, ?)",
                        (ordem_id, str(item["Modelo"]), str(item["Quantidade"])))

    caminho = OUT / f"OP_{numero:04d}.pdf"
    gerar_pdf(caminho, numero, campos, itens)
    return caminho, f"{numero:04d}"

def gerar_pdf(caminho, numero, campos, itens):
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(caminho), pagesize=A4,
                            rightMargin=24, leftMargin=24, topMargin=24, bottomMargin=24)
    story = [Paragraph(f"<b>ORDEM DE PRODUÇÃO — OP {numero:04d}</b>", styles["Title"]), Spacer(1, 14)]
    dados = [
        ["Cliente", campos["cliente"], "Referência", campos["referencia"]],
        ["Solicitante", campos["solicitante"], "Data entrega", campos["data_entrega"]],
        ["Data solicitação", campos["data_solicitacao"], "", ""]
    ]
    cab = Table(dados, colWidths=[70, 200, 70, 207])
    cab.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 0.6, colors.black),
        ("BACKGROUND", (0,0), (0,-1), colors.whitesmoke),
        ("BACKGROUND", (2,0), (2,-1), colors.whitesmoke),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("PADDING", (0,0), (-1,-1), 7)
    ]))
    story += [cab, Spacer(1, 18)]
    linhas = [["Item", "Modelo", "Quantidade", "T", "L1", "L2"]]
    for i, (_, item) in enumerate(itens.iterrows(), start=1):
        linhas.append([str(i), str(item["Modelo"]), str(item["Quantidade"]), "", "", ""])
    tabela = Table(linhas, colWidths=[40, 250, 85, 55, 55, 55], repeatRows=1)
    tabela.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 0.7, colors.black),
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("ALIGN", (0,0), (0,-1), "CENTER"),
        ("ALIGN", (2,0), (-1,-1), "CENTER"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("FONTSIZE", (0,0), (-1,-1), 10),
        ("PADDING", (0,0), (-1,-1), 9)
    ]))
    story += [tabela, Spacer(1, 24),
              Paragraph("Conferência / Observações: _________________________________________________", styles["Normal"])]
    doc.build(story)
