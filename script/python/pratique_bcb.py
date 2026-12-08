#IMPORTANDO AS BIBLIOTECAS
from pathlib import Path # Manipula caminho de arquiivos e diretorio de forma orientado a objeto e independente de sistema 
import requests # Realiza requisição HTTP para consumir e acessar recursos da web de forma simples
import pandas as pd 

# REQUISIÇÃO À API DO BANCO CENTRAL DO BRASIL

URL = ("https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/odata/CnaePorteRecebedor(Database='202501')")

# PARAMETROS DA REQUISIÇÃO
PARAMS = {
    "$format": "json", # formato da resposta (JSON)
    "$top": "1000" # Número máximo de registro a serem retornados 
}

response = requests.get(URL, params=PARAMS, timeout=30)
response.raise_for_status()

# DIRETORIO DE SAIDA (DADOS BRUTOS)

OUTIR = Path(r'dados/raw')

OUTIR.mkdir(parents=True, exist_ok=True)

OUTFILE = OUTIR / "bcb_tabela.csv"


# O caminho principal do Odata está na chave "value"
dados = response.json()['value']


# Converter para DataFrame

df = pd.DataFrame(dados)

# EXIBINDO AS PRIMEIRAS LINHAS 

print(df.head())

# Salvar o CSV

df.to_csv(OUTFILE, encoding="utf-8-sig")

print('Arquivo CSV salvo em:', OUTFILE)


