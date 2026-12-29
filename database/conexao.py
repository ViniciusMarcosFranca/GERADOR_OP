import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "gerador_op.db"

def conectar():
    return sqlite3.connect(DB_PATH)

def inicializar_banco():
    with conectar() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS ordens_producao (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_op INTEGER NOT NULL UNIQUE,
                cliente TEXT,
                referencia TEXT,
                faca TEXT,
                solicitante TEXT,
                data_solicitacao TEXT,
                data_entrega TEXT,
                criada_em TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS itens_op (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ordem_id INTEGER NOT NULL,
                modelo TEXT NOT NULL,
                quantidade TEXT,
                FOREIGN KEY(ordem_id) REFERENCES ordens_producao(id)
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS layouts_nf (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                fingerprint TEXT NOT NULL,
                configuracao TEXT NOT NULL,
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP,
                atualizado_em TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        con.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS ux_layouts_nf_fingerprint_nome
            ON layouts_nf(fingerprint, nome)
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS importacoes_nf (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_arquivo TEXT,
                fingerprint TEXT,
                layout_id INTEGER,
                dados_originais TEXT NOT NULL,
                dados_tratados TEXT NOT NULL,
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(layout_id) REFERENCES layouts_nf(id)
            )
        """)
