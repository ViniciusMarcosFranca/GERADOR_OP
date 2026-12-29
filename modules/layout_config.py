import json
from database.conexao import conectar, inicializar_banco

def salvar_config_layout(nome, fingerprint, configuracao):
    inicializar_banco()
    payload = json.dumps(configuracao, ensure_ascii=False)
    with conectar() as con:
        con.execute("""
            INSERT INTO layouts_nf (nome, fingerprint, configuracao)
            VALUES (?, ?, ?)
            ON CONFLICT(fingerprint, nome) DO UPDATE SET
                configuracao=excluded.configuracao,
                atualizado_em=CURRENT_TIMESTAMP
        """, (nome.strip(), fingerprint, payload))
        return con.execute(
            "SELECT id FROM layouts_nf WHERE fingerprint=? AND nome=?",
            (fingerprint, nome.strip())
        ).fetchone()[0]

def listar_configs_layout():
    inicializar_banco()
    with conectar() as con:
        linhas = con.execute(
            "SELECT id, nome, fingerprint, atualizado_em FROM layouts_nf ORDER BY atualizado_em DESC"
        ).fetchall()
    return [{"id": r[0], "nome": r[1], "fingerprint": r[2], "atualizado_em": r[3]}
            for r in linhas]

def carregar_config_layout(layout_id):
    with conectar() as con:
        linha = con.execute(
            "SELECT nome, fingerprint, configuracao FROM layouts_nf WHERE id=?", (layout_id,)
        ).fetchone()
    if not linha:
        raise ValueError("Configuração de layout não encontrada.")
    return {"nome": linha[0], "fingerprint": linha[1],
            "configuracao": json.loads(linha[2])}

def registrar_importacao_nf(nome_arquivo, fingerprint, layout_id,
                            dados_originais, dados_tratados):
    inicializar_banco()
    with conectar() as con:
        cur = con.execute("""
            INSERT INTO importacoes_nf
            (nome_arquivo, fingerprint, layout_id, dados_originais, dados_tratados)
            VALUES (?, ?, ?, ?, ?)
        """, (nome_arquivo, fingerprint, layout_id,
              json.dumps(dados_originais, ensure_ascii=False),
              json.dumps(dados_tratados, ensure_ascii=False)))
        return cur.lastrowid
