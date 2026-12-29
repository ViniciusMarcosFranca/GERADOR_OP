import hashlib
import io
import re
import pandas as pd
import streamlit as st
from modules.tratamento_nf import converter_quantidade
from modules.layout_config import registrar_importacao_nf

_REGRAS_MODELO = [
    r"^modelo$",
    r"^c[oó]digo$",
    r"^cod$",
    r"^c[oó]digo\s*(do\s*)?(produto|item)$",
    r"^cod\s*(do\s*)?(produto|item)$",
]
_REGRAS_QUANTIDADE = [
    r"^quantidade$",
    r"^qtd$",
    r"^qtde$",
    r"^qte$",
    r"^quantidade\s*(comercial|pedido|produto)$",
]
_REGRAS_DESCRICAO = [
    r"^descri[cç][aã]o$",
    r"^descri[cç][aã]o\s*(do\s*)?(produto|item)$",
]
_REGRAS_REFERENCIA = [
    r"^refer[eê]ncia$",
    r"^ref$",
    r"^refer[eê]ncia\s*(do\s*)?(produto|item)$",
]

def _normalizar_cabecalho(valor):
    texto = re.sub(r"\s+", " ", str(valor).strip().lower())
    texto = texto.replace("  ", " ")
    return texto

def _encontrar_coluna(colunas, regras):
    for regra in regras:
        for coluna in colunas:
            if re.search(regra, _normalizar_cabecalho(coluna), re.I):
                return coluna
    return None

def _inferir_mapeamento(df):
    colunas = list(df.columns)
    return {
        "Modelo": _encontrar_coluna(colunas, _REGRAS_MODELO),
        "Quantidade": _encontrar_coluna(colunas, _REGRAS_QUANTIDADE),
        "Descrição": _encontrar_coluna(colunas, _REGRAS_DESCRICAO),
        "Referência": _encontrar_coluna(colunas, _REGRAS_REFERENCIA),
    }

def _montar_itens(df, mapeamento):
    resultado = pd.DataFrame()
    resultado["Modelo"] = df[mapeamento["Modelo"]].fillna("").astype(str).str.strip()
    resultado["Quantidade"] = df[mapeamento["Quantidade"]].map(converter_quantidade)
    for campo in ["Descrição", "Referência"]:
        coluna = mapeamento.get(campo)
        if coluna:
            resultado[campo] = df[coluna].fillna("").astype(str).str.strip()
    resultado = resultado[
        resultado["Modelo"].ne("") & resultado["Quantidade"].notna()
    ].reset_index(drop=True)
    return resultado

def _processar_excel(excel_bytes):
    abas = pd.read_excel(
        io.BytesIO(excel_bytes),
        sheet_name=None,
        engine="openpyxl",
    )
    for nome_aba, df in abas.items():
        if df.empty:
            continue
        df = df.copy()
        df.columns = [
            str(c).strip() or f"Coluna {i+1}"
            for i, c in enumerate(df.columns)
        ]
        mapeamento = _inferir_mapeamento(df)
        if mapeamento["Modelo"] and mapeamento["Quantidade"]:
            itens = _montar_itens(df, mapeamento)
            if not itens.empty:
                return nome_aba, df, itens
    raise ValueError(
        "Não foi encontrada uma aba com colunas de Modelo e Quantidade "
        "identificáveis automaticamente."
    )

def render_importacao_nf():
    st.title("Importar Excel")
    st.caption("A importação localizará automaticamente Modelo e Quantidade.")
    if st.button("Voltar ao Gerador de OP"):
        st.session_state["tela_importacao"] = False
        st.rerun()

    arquivo = st.file_uploader(
        "Selecione uma planilha Excel .xlsx",
        type=["xlsx"],
        key="nf_arquivo",
    )
    if not arquivo:
        st.info("Selecione uma planilha Excel .xlsx.")
        return None

    excel_bytes = arquivo.getvalue()
    hash_arquivo = hashlib.sha256(excel_bytes).hexdigest()
    if st.session_state.get("nf_hash_arquivo") == hash_arquivo:
        return None

    st.session_state["nf_hash_arquivo"] = hash_arquivo
    try:
        nome_aba, original, itens = _processar_excel(excel_bytes)
    except Exception as exc:
        st.error(f"Erro na importação do Excel: {exc}")
        return None

    registrar_importacao_nf(
        arquivo.name,
        hashlib.sha256(
            f"{nome_aba}:{','.join(str(c) for c in original.columns)}".encode("utf-8")
        ).hexdigest(),
        None,
        original.to_dict(orient="records"),
        itens.to_dict(orient="records"),
    )
    st.session_state["itens_importados"] = itens
    st.session_state["tela_importacao"] = False
    st.success(
        f"{len(itens)} itens importados da aba '{nome_aba}' "
        "e enviados para conferência."
    )
    st.rerun()
    return None
