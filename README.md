# Análise de contratações públicas em São Paulo

Projeto de análise de dados públicos que compara os objetos das contratações publicadas no PNCP para o estado de São Paulo, considerando o primeiro semestre de 2025 e o primeiro semestre de 2026.

O trabalho combina coleta via API do Compras.gov.br, tratamento de dados com Python e Pandas, análise textual e classificação exploratória por palavras-chave. A etapa de análise de serviços também prepara tabelas para exploração no Power BI.

> **Escopo importante:** os dados disponibilizados neste repositório foram coletados com filtro de UF = SP e modalidade configurada como código 5 (Pregão Eletrônico). Portanto, os resultados não representam todas as contratações públicas do estado. A classificação temática é exploratória e não substitui uma classificação oficial.

## Pergunta de pesquisa

Quais tipos de serviços foram mais recorrentes nas contratações públicas do estado de São Paulo no primeiro semestre de 2025 e no primeiro semestre de 2026, e quais mudanças foram observadas entre os dois períodos?

## Principais números da base

| Indicador | 1º semestre de 2025 | 1º semestre de 2026 |
|---|---:|---:|
| Registros coletados | 17.435 | 16.228 |
| Objetos identificados como serviço | 4.128 | 4.226 |
| Participação de serviços na base | 23,68% | 26,04% |

- **33.663** registros no conjunto dos dois períodos.
- **8.354** registros classificados como serviços.
- **5.387** registros permaneceram indefinidos na etapa de identificação entre serviço e não serviço.
- Entre os serviços, **2.912** foram classificados como “Outros serviços” (aproximadamente 34,85%). Esse volume reforça a necessidade de revisar e evoluir as regras de categorização.

Os números acima são os resultados registrados no notebook de análise. Recomenda-se executar novamente o fluxo antes de publicar uma versão final do dashboard.

## Estrutura do repositório

```text
.
├── ProjetoGov.ipynb
├── Desafio_F_Comparacao_SP_2025_2026 (1).ipynb
├── Desafio_F_Analise_Servicos_SP_2025_2026.ipynb
├── contratacoes_sp_2025_S1.parquet
├── contratacoes_sp_2026_S1.parquet
├── comparacao_palavras_2025_2026_sp.parquet
├── freq_bigramas_sp_2025_S1.parquet
├── freq_bigramas_sp_2026_S1.parquet
├── freq_palavras_sp_2025_S1.parquet
├── freq_palavras_sp_2026_S1.parquet
├── src/
│   └── preparar_dados_powerbi.py
├── docs/
│   └── POWER_BI.md
├── dashboard/
│   └── README.md
├── requirements.txt
└── .gitignore
```

Os notebooks originais foram mantidos para preservar o histórico do trabalho. O notebook `ProjetoGov.ipynb` contém uma exploração anterior, com recorte e pergunta de pesquisa diferentes; para reproduzir a comparação do primeiro semestre de 2025 com o primeiro semestre de 2026, utilize os notebooks `Desafio_F_...`.

## Tecnologias

- Python
- Pandas e NumPy
- Requests
- Matplotlib
- Parquet
- Processamento textual básico (normalização, tokens e frequência de palavras/bigramas)
- Power BI (camada de visualização planejada)

## Como executar

1. Clone o repositório.
2. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

3. Execute o notebook `Desafio_F_Analise_Servicos_SP_2025_2026.ipynb` para reproduzir a identificação e classificação dos serviços.
4. Para preparar os arquivos de integração com o Power BI, execute na raiz do projeto:

   ```bash
   python src/preparar_dados_powerbi.py
   ```

5. Importe os CSVs gerados em `dashboard/data/` no Power BI Desktop. O roteiro de páginas, medidas e cuidados está em [docs/POWER_BI.md](docs/POWER_BI.md).

## Como interpretar os resultados

A análise mede a quantidade de **registros de contratação**. Ela não mede quantidade de itens, unidades adquiridas, contratos efetivamente executados ou gasto público total.

O campo `valorTotalHomologado` pode estar ausente. Por isso, qualquer soma financeira deve ser acompanhada da cobertura de registros com valor preenchido. Não interprete ausência de valor homologado como valor zero.

As regras de palavras-chave são heurísticas: um mesmo objeto pode mencionar mais de um assunto, e a ordem das regras influencia a categoria atribuída. “Outros serviços” e “Indefinido” devem permanecer visíveis para que a qualidade da classificação possa ser avaliada.

## Próximas evoluções

- Revisar amostras de “Outros serviços” e “Indefinido” e documentar ajustes nas regras.
- Criar testes automatizados para as funções de normalização e classificação.
- Separar coleta, transformação e análise em módulos Python reutilizáveis.
- Adicionar métricas de qualidade e cobertura da coleta.
- Construir e validar o relatório final no Power BI.

## Fonte dos dados

API de Dados Abertos do Compras.gov.br, módulo de consulta de contratações PNCP:

`https://dadosabertos.compras.gov.br/modulo-contratacoes/1_consultarContratacoes_PNCP_14133`

Os dados são públicos. Consulte a documentação e as condições de uso da API antes de automatizar novas coletas.
