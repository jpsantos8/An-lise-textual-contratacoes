# Guia do dashboard no Power BI

## Objetivo

Apresentar a comparação das contratações públicas registradas para São Paulo no 1º semestre de 2025 e no 1º semestre de 2026, com foco na identificação de serviços e na distribuição temática desses registros.

## Preparação dos dados

Na raiz do repositório, execute:

```bash
python src/preparar_dados_powerbi.py
```

O script cria os arquivos em `dashboard/data/`:

- `fato_contratacoes.csv`: um registro por contratação, incluindo período, objeto, classificação e valores disponíveis.
- `resumo_categorias.csv`: quantidade e participação de cada categoria de serviço por período.
- `resumo_periodos.csv`: volume total, serviços identificados, não serviços e indefinidos por período.
- `frequencia_termos.csv`: termos mais recorrentes nos objetos classificados como serviço.

Importe os quatro arquivos no Power BI Desktop. Os CSVs são saídas derivadas dos Parquet versionados na raiz.

## Páginas sugeridas

### 1. Visão geral

- Cartões: total de registros, serviços identificados, participação de serviços e registros indefinidos.
- Colunas agrupadas: total de registros por semestre.
- Colunas agrupadas ou 100% empilhadas: composição entre serviço, não serviço e indefinido.
- Segmentadores: período e modalidade, quando aplicável.

### 2. Perfil dos serviços

- Barras horizontais: quantidade de registros por categoria, comparando 2025 e 2026.
- Matriz: categoria, quantidade, participação e variação percentual.
- Cartão: percentual de “Outros serviços” no total classificado como serviço.
- Segmentadores: período e categoria.

### 3. Dimensão financeira

- Barras: soma do valor homologado por categoria e período.
- Cartões: valor homologado total e cobertura de registros com valor informado.
- Tabela: quantidade de registros, quantidade com valor preenchido, soma e mediana.

**Cuidado:** a soma de `valorTotalHomologado` considera apenas valores preenchidos. Exiba a cobertura ao lado dos totais e não trate nulos como evidência de valor zero.

### 4. Exploração textual

- Barras: termos mais frequentes em cada período.
- Tabela: objeto da contratação, categoria e período.
- Segmentadores: período e categoria.

## Medidas DAX sugeridas

Crie as medidas sobre a tabela `fato_contratacoes`:

```DAX
Total de Registros =
COUNTROWS(fato_contratacoes)

Serviços Identificados =
CALCULATE(
    [Total de Registros],
    fato_contratacoes[tipo_objeto] = "servico"
)

Não Serviços =
CALCULATE(
    [Total de Registros],
    fato_contratacoes[tipo_objeto] = "nao_servico"
)

Indefinidos =
CALCULATE(
    [Total de Registros],
    fato_contratacoes[tipo_objeto] = "indefinido"
)

Participação de Serviços =
DIVIDE([Serviços Identificados], [Total de Registros])

Valor Homologado =
SUM(fato_contratacoes[valorTotalHomologado])

Registros com Valor Homologado =
CALCULATE(
    [Total de Registros],
    NOT ISBLANK(fato_contratacoes[valorTotalHomologado])
)

Cobertura do Valor Homologado =
DIVIDE([Registros com Valor Homologado], [Total de Registros])
```

Formate `Participação de Serviços` e `Cobertura do Valor Homologado` como percentual, e `Valor Homologado` como moeda em reais.

Para comparar períodos, use `periodo` como eixo ou segmentador. A comparação de categorias deve filtrar `tipo_objeto = "servico"`.

## Identidade visual sugerida

- Fundo claro e poucos elementos decorativos.
- Azul escuro para títulos e elementos estruturais.
- Uma cor para 2025 e outra para 2026, mantendo a mesma associação em todas as páginas.
- Destaque visual para “Outros serviços” e “Indefinido”, pois são importantes para comunicar limitações da classificação.
- Prefira rótulos diretos, unidades explícitas e títulos que expliquem o que está sendo contado.

## Limitações que devem aparecer no relatório

1. Recorte geográfico: estado de São Paulo.
2. Recorte temporal: primeiros semestres de 2025 e 2026.
3. Modalidade: código 5, Pregão Eletrônico, conforme configuração da coleta original.
4. Unidade de análise: registro de contratação.
5. Classificação: heurística baseada em palavras-chave, não taxonomia oficial.
6. Valores financeiros: cobertura incompleta de `valorTotalHomologado` pode afetar comparações.
7. Registros indefinidos e “Outros serviços” não devem ser ocultados.

## Checklist de validação antes de publicar

- [ ] Os totais do Power BI conferem com os totais dos Parquet.
- [ ] Os filtros de período e categoria funcionam em todas as páginas.
- [ ] Os valores nulos não foram convertidos indevidamente em zero.
- [ ] Os gráficos mostram claramente que a contagem é de registros.
- [ ] “Outros serviços” e “Indefinido” estão visíveis.
- [ ] O recorte de SP, semestre e modalidade está explícito.
