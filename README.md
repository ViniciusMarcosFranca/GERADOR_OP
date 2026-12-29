# Gerador de OP

## Requisitos
- Python 3.10 ou superior
- Windows, macOS ou Linux

## Instalação
Abra o terminal dentro da pasta do projeto e execute:

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Instale as bibliotecas:
```bash
pip install -r requirements.txt
```

Inicie o sistema:
```bash
streamlit run app.py
```

## O que esta versão já faz
- Recebe uma planilha Excel `.xlsx` escolhida pelo usuário.
- Lê todas as abas da planilha e permite escolher a aba.
- Detecta automaticamente as colunas de modelo e quantidade.
- Permite revisar e editar os itens antes da emissão.
- Gera número sequencial geral.
- Registra a OP e seus itens no SQLite.
- Gera PDF em formato paisagem com opções T, L1 e L2 para marcação manual.
- Importa planilha Excel diretamente.
- Localiza automaticamente uma aba com Modelo e Quantidade.
- Converte quantidades brasileiras para valores numéricos.
- Envia os itens diretamente para a conferência da OP.
- Não apresenta análise Power Query.
- Converte quantidades brasileiras para valores numéricos.
- Identifica duplicidades Modelo + Quantidade.

## Limitações conhecidas
Arquivos `.xlsx` com cabeçalhos diferentes podem exigir associação manual.
Sempre confira os dados antes de emitir a OP.

## Próximas melhorias
- Cadastro de clientes, referências e facas.
- Validação de quantidades e itens.
- Histórico e reimpressão de OPs.
