import streamlit as st
import pandas as pd
from datetime import date
from modules.gerar_op import salvar_op_e_gerar_pdf
from modules.ui_importacao import render_importacao_nf

st.set_page_config(page_title="Gerador de OP", page_icon="📋", layout="wide")
st.title("📋 Gerador de Ordem de Produção")
st.caption("Importação Excel, conferência e geração de OP")

if "conferencia_key" not in st.session_state:
    st.session_state["conferencia_key"] = 0

if st.button("Gerar nova OP", type="secondary"):
    st.session_state.pop("itens_importados", None)
    st.session_state["campo_cliente"] = ""
    st.session_state["campo_referencia"] = ""
    st.session_state["campo_solicitante"] = ""
    st.session_state["campo_data_solicitacao"] = date.today()
    st.session_state["campo_data_entrega"] = date.today()
    st.session_state["nf_hash_arquivo"] = None
    st.session_state["conferencia_key"] += 1
    st.session_state["tela_importacao"] = False
    st.rerun()

if "tela_importacao" not in st.session_state:
    st.session_state["tela_importacao"] = False

if st.session_state["tela_importacao"]:
    render_importacao_nf()
    st.stop()

st.header("1. Dados da Ordem de Produção")
c1, c2, c3 = st.columns(3)
with c1:
    cliente = st.text_input("Cliente", key="campo_cliente")
    referencia = st.text_input("Referência", key="campo_referencia")
with c2:
    solicitante = st.text_input("Solicitante", key="campo_solicitante")
    data_solicitacao = st.date_input(
        "Data de solicitação", key="campo_data_solicitacao"
    )
with c3:
    data_entrega = st.date_input("Data de entrega", key="campo_data_entrega")

st.divider()
st.header("2. Importar planilha Excel")
if st.button("Importar Excel", type="primary"):
    st.session_state["tela_importacao"] = True
    st.rerun()

st.subheader("3. Conferir e ajustar itens")
dados = st.session_state.get("itens_importados")
if dados is None:
    dados = pd.DataFrame(columns=["Modelo", "Quantidade", "Descrição", "Referência"])
if not dados.empty:
    dados = dados.copy()
    for coluna in ["Gravação T", "Gravação L1", "Gravação L2"]:
        if coluna not in dados.columns:
            dados[coluna] = False
editado = st.data_editor(
    dados,
    use_container_width=True,
    num_rows="dynamic",
    key=f"conferencia_itens_{st.session_state['conferencia_key']}",
    column_config={
        "Gravação T": st.column_config.CheckboxColumn(),
        "Gravação L1": st.column_config.CheckboxColumn(),
        "Gravação L2": st.column_config.CheckboxColumn(),
    },
)
st.caption("A gravação também será impressa com opções para marcação manual.")
if st.button("Gerar OP e salvar", type="primary", disabled=editado.empty):
    campos = {
        "cliente": cliente, "referencia": referencia,
        "solicitante": solicitante,
        "data_solicitacao": data_solicitacao.isoformat(),
        "data_entrega": data_entrega.isoformat()
    }
    caminho, numero = salvar_op_e_gerar_pdf(campos, editado)
    st.success(f"OP {numero} gerada com sucesso!")
    with open(caminho, "rb") as f:
        st.download_button("Baixar OP em PDF", f, file_name=f"OP_{numero}.pdf",
                           mime="application/pdf")

st.divider()
st.caption("Gerador de OP — projeto em desenvolvimento. Confira os dados antes de emitir a ordem.")
