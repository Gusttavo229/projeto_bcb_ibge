
# 📊 Tratamento e Validação de Dados — Estatísticas Pix (BCB)

Projeto desenvolvido no **Módulo 18 (EBAC)** para extração, limpeza, validação e transformação de dados públicos da API de Dados Abertos do Banco Central do Brasil (`EstatisticasTransacoesPix`), utilizando **Python (Pandas)** e **Power Query (Linguagem M)**.

---

## 📁 Estrutura do Projeto

```text
projeto_bcb_ibge/
├── dados/
│   ├── raw/
│   │   └── bcb_tabela.csv                        # Dados brutos extraídos da API
│   └── ready/
│       └── ready/
│           ├── dados_tratadosbcb_tabela.csv      # Dados tratados (CSV padrão UTF-8)
│           └── dados_tratadosbcb_tabela.parquet  # Dados tratados (formato colunar Parquet)
├── script/
│   └── python/                                   # Scripts de coleta e tratamento
└── README.md                                     # Documentação e evidências
```

---

## ⚙️ Tratamentos Realizados (Python & Power Query)

Ambos os fluxos (Python e Power Query) aplicam as mesmas regras de padronização e qualidade:

1. **Remoção de Coluna Residual:** Exclusão da coluna de índice automático (`Unnamed: 0` / `Column1`).
2. **Padronização de Colunas (`snake_case`):** Renomeação dos cabeçalhos abreviados para nomes descritivos em minúsculo (`ano_mes`, `tipo_pessoa`, `forma_iniciacao`, `cnae_secao`, `qtd_lancamentos`, `valor_lancamentos`, etc.).
3. **Tratamento de Nulos e Duplicidades:** Remoção de linhas duplicadas (`drop_duplicates` / `Table.Distinct`) e substituição de `"NA"` por `"Não se aplica"` nas colunas `porte` e `finalidade` (preservando registros válidos de Pessoa Física).
4. **Tipagem e Filtro de Consistência:** Conversão de quantidades para inteiro (`int64`), valores monetários para decimal (`float64` / cultura `en-US`) e filtragem de transações com `valor_lancamentos > 0`.
5. **Criação de Chave Sequencial (`id`):** Inserção da coluna `id` (`1, 2, 3...`) na primeira posição da tabela após os filtros para identificação única dos registros.

---

## 🔄 Implementação em Power Query (Linguagem M)

Para consumo direto no **Excel** ou **Power BI**, o tratamento foi replicado via Editor Avançado do Power Query:

```powerquery
let
    Fonte = Csv.Document(File.Contents("C:\Users\gusta\OneDrive\Documentos\projetos-python-EBAC\projeto_bcb_ibge\dados\raw\bcb_tabela.csv"), [Delimiter=",", Columns=16, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    CabecalhosPromovidos = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    RemoverIndice = Table.RemoveColumns(CabecalhosPromovidos, {"Column1"}, MissingField.Ignore),
    ColunasRenomeadas = Table.RenameColumns(RemoverIndice, {
        {"AnoMes", "ano_mes"}, {"tipopessoa", "tipo_pessoa"}, {"formainic", "forma_iniciacao"},
        {"cnssecao", "cnae_secao"}, {"mesmatit", "mesma_titularidade"}, {"naturezarel", "natureza_relacao"},
        {"qtpagador", "qtd_pagador"}, {"qtrecebedor", "qtd_recebedor"}, {"qtlanliq", "qtd_lancamentos"},
        {"vllanliq", "valor_lancamentos"}, {"vlcompra", "valor_compra"}, {"vldinespec", "valor_dinheiro_especie"}
    }),
    TratarPorteNA = Table.ReplaceValue(ColunasRenomeadas, "NA", "Não se aplica", Replacer.ReplaceValue, {"porte"}),
    TratarFinalidadeNA = Table.ReplaceValue(TratarPorteNA, "NA", "Não se aplica", Replacer.ReplaceValue, {"finalidade"}),
    RemoverDuplicadas = Table.Distinct(TratarFinalidadeNA),
    TiposAlterados = Table.TransformColumnTypes(RemoverDuplicadas, {
        {"ano_mes", Int64.Type}, {"qtd_pagador", Int64.Type}, {"qtd_recebedor", Int64.Type}, {"qtd_lancamentos", Int64.Type},
        {"valor_lancamentos", type number}, {"valor_compra", type number}, {"valor_dinheiro_especie", type number}
    }, "en-US"),
    FiltrarConsistencia = Table.SelectRows(TiposAlterados, each ([valor_lancamentos] <> null and [valor_lancamentos] > 0)),
    AdicionarID = Table.AddIndexColumn(FiltrarConsistencia, "id", 1, 1, Int64.Type),
    ReordenarColunas = Table.ReorderColumns(AdicionarID, {"id", "ano_mes", "tipo_pessoa", "forma_iniciacao", "finalidade", "porte", "mei", "cnae_secao", "mesma_titularidade", "natureza_relacao", "qtd_pagador", "qtd_recebedor", "qtd_lancamentos", "valor_lancamentos", "valor_compra", "valor_dinheiro_especie"})
in
    ReordenarColunas
```

---

## ✅ Evidências de Validação

### 1. Resumo Comparativo (Antes vs. Depois)

| Métrica de Qualidade          |           Bruto (`raw`)           |             Tratado (`ready`)             |
| :----------------------------- | :----------------------------------: | :------------------------------------------: |
| **Total de Colunas**     |  `16` *(com índice residual)*  | `16` *(15 métricas/atributos + `id`)* |
| **Valores Nulos**        | `0` *(mascarados como `"NA"`)* |           `0` *(padronizados)*           |
| **Registros Duplicados** |                `0`                |                    `0`                    |
| **Formatos de Saída**   |               `.csv`               |           `.csv` e `.parquet`           |

### 2. Verificação de Tipos (`df.dtypes`)

```text
id                          int64
ano_mes                     int64
tipo_pessoa                object
forma_iniciacao            object
finalidade                 object
porte                      object
mei                        object
cnae_secao                 object
mesma_titularidade         object
natureza_relacao           object
qtd_pagador                 int64
qtd_recebedor               int64
qtd_lancamentos             int64
valor_lancamentos         float64
valor_compra              float64
valor_dinheiro_especie    float64
```

### 3. Amostra dos Dados Tratados (`df.head(3)`)

| id | ano_mes | tipo_pessoa | forma_iniciacao |   finalidade   |    porte    | mei | cnae_secao                                                     | qtd_lancamentos | valor_lancamentos |
| :-: | :-----: | :---------: | :-------------: | :------------: | :----------: | :-: | :------------------------------------------------------------- | :-------------: | :---------------: |
| 1 | 202601 |     PJ     |       N/D       | Não se aplica | Microempresa |  N  | N - Atividades administrativas e servicos complementares       |      12306      |    34603287.12    |
| 2 | 202605 |     PJ     |      DICT      |      Pix      | Microempresa |  N  | K - Atividades financeiras, de seguros e servicos relacionados |     148885     |   1299456292.80   |
| 3 | 202509 |     PJ     |      QRDN      |      Pix      |    Demais    |  N  | N - Atividades administrativas e servicos complementares       |      1701      |    24023874.31    |

---

## 🚀 Como Executar

* **Via Python:**
  ```bash
  pip install pandas requests pyarrow openpyxl
  python script/python/tratamento_bcb.py
  ```
* **Via Power Query (Excel / Power BI):** Copiar o código M acima em **Obter Dados > Consulta Nula > Editor Avançado**.
