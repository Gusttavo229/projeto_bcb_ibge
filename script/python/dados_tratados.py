# IMPPORTANTO ÀS BIBLIOTECAS
from pathlib import Path
import pandas as pd

# 1. DEFINIÇÃO DOS CAMINHOS ATUALIZADOS
BASE_DATA_DIR = Path(
    r"C:\Users\gusta\OneDrive\Documentos\projetos-python-EBAC\projeto_bcb_ibge\dados"
)

RAW_FILE = BASE_DATA_DIR / "raw" / "bcb_tabela.csv"

READY_DIR = Path(
    r"C:\Users\gusta\OneDrive\Documentos\projetos-python-EBAC\projeto_bcb_ibge\dados\ready\ready"
)
READY_DIR.mkdir(parents=True, exist_ok=True)

OUT_CSV = READY_DIR / "dados_tratadosbcb_tabela.csv"
OUT_PARQUET = READY_DIR / "dados_tratadosbcb_tabela.parquet"

# 2. LEITURA DOS DADOS BRUTOS
try:
  df = pd.read_csv(RAW_FILE)
except Exception:
  df = pd.read_excel(RAW_FILE)

# 3. TRATAMENTO DOS DADOS
if "Unnamed: 0" in df.columns:
  df = df.drop(columns=["Unnamed: 0"])

colunas_renomeadas = {
    "AnoMes": "ano_mes",
    "tipopessoa": "tipo_pessoa",
    "formainic": "forma_iniciacao",
    "finalidade": "finalidade",
    "porte": "porte",
    "mei": "mei",
    "cnssecao": "cnae_secao",
    "mesmatit": "mesma_titularidade",
    "naturezarel": "natureza_relacao",
    "qtpagador": "qtd_pagador",
    "qtrecebedor": "qtd_recebedor",
    "qtlanliq": "qtd_lancamentos",
    "vllanliq": "valor_lancamentos",
    "vlcompra": "valor_compra",
    "vldinespec": "valor_dinheiro_especie",
}
df = df.rename(columns=colunas_renomeadas)

df["porte"] = df["porte"].fillna("Não se aplica")
df["finalidade"] = df["finalidade"].fillna("Não se aplica")
df = df.drop_duplicates().dropna()

colunas_inteiras = ["ano_mes", "qtd_pagador", "qtd_recebedor", "qtd_lancamentos"]
for col in colunas_inteiras:
  df[col] = pd.to_numeric(df[col], errors="coerce").astype("int64")

colunas_decimais = [
    "valor_lancamentos",
    "valor_compra",
    "valor_dinheiro_especie",
]
for col in colunas_decimais:
  df[col] = pd.to_numeric(df[col], errors="coerce").astype("float64")

df = df[df["valor_lancamentos"] > 0]

# NOVO: Adiciona a coluna 'id' sequencial na primeira posição (índice 0)
df.insert(0, "id", range(1, len(df) + 1))

# 4. VALIDAÇÃO PÓS-TRATAMENTO
print("=== EVIDÊNCIAS APÓS O TRATAMENTO ===")
print(f"Dimensões (linhas, colunas): {df.shape}")
print(f"\nTipos de dados:\n{df.dtypes}\n")
print(f"Valores nulos:\n{df.isnull().sum()}\n")
print(f"Linhas duplicadas: {df.duplicated().sum()}\n")
print(df.head())

# 5. EXPORTAÇÃO PARA CSV E PARQUET
df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
df.to_parquet(OUT_PARQUET, index=False)

print("\nArquivos salvos com sucesso:")
print("-> CSV:", OUT_CSV)
print("-> Parquet:", OUT_PARQUET)
