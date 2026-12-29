import re
import pandas as pd

def normalizar_colunas(df):
    resultado = df.copy()
    usados = set()
    nomes = []
    for i, valor in enumerate(resultado.columns):
        base = str(valor).strip() or f"Coluna {i+1}"
        nome = base
        contador = 2
        while nome in usados:
            nome = f"{base} ({contador})"
            contador += 1
        usados.add(nome)
        nomes.append(nome)
    resultado.columns = nomes
    return resultado

def remover_colunas(df, colunas):
    return df.drop(columns=[c for c in colunas if c in df.columns], errors="ignore")

def remover_linhas_vazias(df):
    mascara = df.fillna("").astype(str).apply(
        lambda row: row.str.strip().eq("").all(), axis=1
    )
    return df.loc[~mascara].dropna(how="all")

def aplicar_filtros(df, filtros):
    resultado = df.copy()
    for filtro in filtros:
        coluna = filtro["coluna"]
        valores = set(str(v) for v in filtro["valores"])
        if coluna not in resultado.columns:
            continue
        atual = resultado[coluna].fillna("").astype(str)
        mascara = atual.isin(valores)
        resultado = resultado[~mascara] if filtro["modo"] == "Excluir" else resultado[mascara]
    return resultado

def ordenar(df, coluna, crescente=True):
    if coluna not in df.columns:
        return df
    return df.sort_values(coluna, ascending=crescente, na_position="last").reset_index(drop=True)

def converter_quantidade(valor):
    if pd.isna(valor):
        return None
    texto = str(valor).strip()
    if not texto:
        return None
    texto = texto.replace("\u00a0", "").replace(" ", "")
    if "," in texto and "." in texto:
        if texto.rfind(",") > texto.rfind("."):
            texto = texto.replace(".", "").replace(",", ".")
        else:
            texto = texto.replace(",", "")
    elif "," in texto:
        texto = texto.replace(",", ".")
    texto = re.sub(r"[^\d.+-]", "", texto)
    try:
        numero = float(texto)
        return int(numero) if numero.is_integer() else numero
    except (ValueError, OverflowError):
        return None

def identificar_duplicidades(df, colunas=None):
    if df.empty:
        return df
    subset = [c for c in (colunas or list(df.columns)) if c in df.columns]
    if not subset:
        return df.iloc[0:0]
    return df[df.duplicated(subset=subset, keep=False)]

def finalizar_mapeamento(df, mapeamento):
    modelo_col = mapeamento.get("Modelo")
    quantidade_col = mapeamento.get("Quantidade")
    if not modelo_col or not quantidade_col:
        raise ValueError("Modelo e Quantidade são obrigatórios.")
    if modelo_col not in df.columns or quantidade_col not in df.columns:
        raise ValueError("Uma coluna associada não existe na tabela atual.")
    resultado = pd.DataFrame()
    resultado["Modelo"] = df[modelo_col].fillna("").astype(str).str.strip()
    resultado["Quantidade"] = df[quantidade_col].map(converter_quantidade)
    for campo, coluna in mapeamento.items():
        if campo in ("Modelo", "Quantidade") or not coluna or coluna not in df.columns:
            continue
        resultado[campo] = df[coluna].fillna("").astype(str).str.strip()
    resultado = resultado[
        resultado["Modelo"].ne("") & resultado["Quantidade"].notna()
    ].reset_index(drop=True)
    return resultado
