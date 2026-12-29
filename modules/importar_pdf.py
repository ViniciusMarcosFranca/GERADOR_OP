import io
import re
import hashlib
import pdfplumber
import pandas as pd

def extrair_tabelas_pdf(pdf_bytes):
    """Extrai tabelas detectáveis de todas as páginas do PDF."""
    resultados = []
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for pagina in pdf.pages:
            for tabela in pagina.extract_tables() or []:
                if tabela and len(tabela) >= 2:
                    # Usa a primeira linha como cabeçalho quando possível.
                    cabecalho = tabela[0]
                    corpo = tabela[1:]
                    if not any(str(x or "").strip() for x in cabecalho):
                        cabecalho = [f"Coluna {i+1}" for i in range(len(cabecalho))]
                        corpo = tabela
                    cabecalho = _limpar_cabecalho(cabecalho, len(cabecalho))
                    df = pd.DataFrame(corpo, columns=cabecalho)
                    resultados.append(df)
    return resultados

def _limpar_cabecalho(cabecalho, quantidade):
    resultado = []
    usados = set()
    for i, valor in enumerate(cabecalho[:quantidade]):
        texto = str(valor or "").strip()
        base = texto or f"Coluna {i+1}"
        candidato = base
        contador = 2
        while candidato in usados:
            candidato = f"{base} ({contador})"
            contador += 1
        usados.add(candidato)
        resultado.append(candidato)
    return resultado

def extrair_texto_pdf(pdf_bytes):
    partes = []
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for numero, pagina in enumerate(pdf.pages, start=1):
            partes.append(f"--- Página {numero} ---\n{pagina.extract_text() or '[Sem texto selecionável]'}")
    return "\n\n".join(partes)

def extrair_dados_pdf(pdf_bytes):
    """Retorna tabelas, texto e uma assinatura aproximada do layout."""
    tabelas = extrair_tabelas_pdf(pdf_bytes)
    texto = extrair_texto_pdf(pdf_bytes)
    texto_normalizado = re.sub(r"\s+", " ", texto).strip()
    texto_layout = re.sub(r"\d+", "#", texto_normalizado)
    fingerprint = hashlib.sha256(texto_layout[:4000].encode("utf-8")).hexdigest()
    return tabelas, texto, fingerprint

def converter_texto_em_tabela(texto):
    """Fallback para PDFs sem tabela detectada; usa separadores e múltiplos espaços."""
    linhas = []
    for linha in texto.splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("--- Página"):
            continue
        partes = re.split(r"\s{2,}|\t|\|", linha)
        partes = [p.strip() for p in partes if p.strip()]
        if partes:
            linhas.append(partes)
    if not linhas:
        return pd.DataFrame()
    largura = max(len(x) for x in linhas)
    cabecalho = _limpar_cabecalho([f"Coluna {i+1}" for i in range(largura)], largura)
    return pd.DataFrame(linhas, columns=cabecalho)
