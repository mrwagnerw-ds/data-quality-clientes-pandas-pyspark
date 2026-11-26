# Pipeline de Limpeza, Validação e Qualidade de Dados de Clientes (Pandas & PySpark)

Projeto prático de **Engenharia de Dados** focado na construção de um pipeline de **Data Quality** para dados cadastrais de clientes provenientes de múltiplas fontes, com problemas propositais de formatação, tipagem, preenchimento e consistência.

O projeto é desenvolvido em **duas etapas**:
1. **Parte 1 — Python e Pandas:** implementação modular das regras de limpeza, padronização, validação, segregação entre aprovados e quarentena, relatório de qualidade e análises.
2. **Parte 2 — Databricks e PySpark:** migração das mesmas regras para processamento distribuído com funções nativas do Spark, evitando `.toPandas()` no processamento principal.

---

## Contexto e Objetivo

A base de entrada (`base_clientes_tratamento_dados.xlsx`, aba `dados_brutos`) contém **1.000 registros sintéticos** distribuídos em **9 colunas** (`id_cliente`, `nome`, `cpf_cnpj`, `data_nascimento`, `telefone`, `email`, `data_cadastro`, `valor_compra`, `ativo`), apresentando heterogeneidade de formatos, ausências e registros inválidos.

O objetivo é construir rotinas **reutilizáveis, tolerantes a falhas e independentes da posição das linhas** (sem alterações manuais por índice) que gerem:
* `df_tratado`: base padronizada, corretamente tipada e enriquecida com flags de validação, `registro_valido` e `motivos_invalidacao`.
* `df_validos`: registros que atendem a todas as regras de qualidade.
* `df_quarentena`: registros rejeitados, preservando `motivos_invalidacao` para auditoria e correção.
* Relatório consolidado de métricas de **Data Quality** e análise exploratória dos resultados.

---

## Fluxo do Pipeline

```text
Dados brutos (1.000 registros)
       │
       ▼
Padronização e conversão de tipos
       │
       ▼
Validação de campos e regras de negócio
       │
       ▼
Consolidação: registro_valido & motivos_invalidacao
       │
       ├──────────────────────────┬──────────────────────────┐
       ▼                          ▼                          ▼
 df_validos             df_quarentena            Relatório Data Quality
```

Regras de Tratamento e Validação Implementadas
id_cliente: remoção de espaços, tratamento de vazios/nulos, conversão para inteiro e validação de identificador numérico positivo.

nome: remoção de espaços nas extremidades e espaços duplicados internos, padronização de capitalização e preservação de valores ausentes como nulos.

cpf_cnpj: remoção de caracteres de formatação (., -, /, espaços), criação de documento, tipo_documento (CPF para 11 dígitos, CNPJ para 14 dígitos, inválido caso contrário) e documento_valido (incluindo rejeição de sequências repetidas/inválidas e validação dos dígitos verificadores).

data_nascimento e idade: conversão de múltiplos formatos para tipo de data, invalidação de datas impossíveis ou futuras (convertidas para nulo), cálculo da idade exata na data de execução considerando aniversário no ano corrente e invalidação de idades negativas ou superiores a 120 anos.

telefone: geração de telefone_padronizado (55 + DDD + número com 8 ou 9 dígitos, apenas dígitos, tratando caracteres alfabéticos) e telefone_valido.

email: geração de email_padronizado (sem espaços extras, em minúsculas) e email_valido via expressão regular.

data_cadastro: conversão para tipo de data, mantendo nulos/ausentes e invalidando datas impossíveis.

valor_compra: conversão para tipo numérico a partir de formatos variados (incluindo moeda/separadores), marcando valores não numéricos ou negativos (< 0) como inválidos.

ativo: padronização para booleano a partir de variações de verdadeiro/falso (case-insensitive) e conversão de valores fora do padrão para nulo.

Validação global e motivos: geração de registro_valido (booleano) e motivos_invalidacao (lista com todas as falhas identificadas no registro, ou [] quando válido).

Métricas do Relatório de Data Quality
O relatório apresenta, no mínimo:

total_registros, registros_validos, registros_invalidos e percentual_registros_validos

Quantidade de documentos_invalidos, telefones_invalidos, emails_invalidos, datas_nascimento_invalidas, datas_cadastro_invalidas e valores_compra_invalidos

valor_total_compras_validas e valor_medio_compras_validas

Parte 2 — Databricks e PySpark
Após a validação com Pandas, o mesmo pipeline é reproduzido no Databricks utilizando PySpark e Spark DataFrame:

Priorização de funções nativas do Spark (pyspark.sql.functions) para strings, regex, tipagem, nulos, condicionais, arrays, datas e agregações.

Evitar .toPandas() no processamento principal e justificar qualquer uso de UDF (caso necessária).

Comparação técnica entre Pandas e PySpark (simplicidade, complexidade, lazy evaluation, transformations vs. actions, desempenho e escalabilidade para pequenos vs. grandes volumes).

Estrutura Sugerida do Repositório
Plaintext
├── data/
│   └── base_clientes_tratamento_dados.xlsx
├── notebooks/
│   ├── 01_qualidade_dados_pandas.ipynb
│   └── 02_qualidade_dados_pyspark_databricks.ipynb
├── src/                      # (opcional) módulos Python reutilizáveis
├── README.md
└── requirements.txt