# IMPORTANDO ÁS BIBLIOTECAS 

from pathlib import Path 
import  requests

# REQUISIÇÃO À API DO IBGE
XLS_URL = "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2025/POP2025_20260828.xls"

 
resp = requests.get(XLS_URL, stream=True, timeout=60)
resp.raise_for_status()



# DIRETORIO DE SAIDA (DADOS BRUTOS)

OUTIR = Path(r'C:\Users\gusta\OneDrive\Documentos\projetos-python-EBAC\projeto_bcb_ibge\dados\raw')

OUTIR.mkdir(parents=True, exist_ok=True)

XLS_LOCAL = OUTIR / "pop_ibge_2025.xls"


# VERIFICAÇÃO DE ERRO

with open(XLS_LOCAL, 'wb') as f:
    for chunk in resp.iter_content(chunk_size=8192):
        if chunk:
            f.write(chunk)
print("Arquivo salvo em:", XLS_LOCAL)            
    
