"""Prepara arquivos CSV para o dashboard Power BI.

Execute na raiz do repositório:
    python src/preparar_dados_powerbi.py

A classificação reproduz as regras exploratórias do notebook de serviços.
Ela não representa uma taxonomia oficial.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "dashboard" / "data"
PERIOD_FILES = {
    "2025_S1": ROOT / "contratacoes_sp_2025_S1.parquet",
    "2026_S1": ROOT / "contratacoes_sp_2026_S1.parquet",
}

INDICADORES_SERVICO = [
    "servico", "servicos", "prestacao", "manutencao", "limpeza",
    "conservacao", "higienizacao", "vigilancia", "seguranca",
    "monitoramento", "transporte", "consultoria", "assessoria",
    "suporte tecnico", "apoio tecnico", "locacao", "outsourcing",
    "instalacao", "reparo", "calibracao", "inspecao", "laudo",
    "projeto", "treinamento", "capacitacao",
]
INDICADORES_BENS = [
    "aquisicao de", "aquisicao", "fornecimento de", "fornecimento",
    "compra de", "materiais", "medicamentos", "equipamentos",
    "veiculos", "mobiliario", "generos alimenticios",
    "material de", "pecas e acessorios",
]
REGRAS_CATEGORIA = [
    ("Tecnologia da Informação", [
        "tecnologia da informacao", "sistema de informacao",
        "sistema informatizado", "software", "hardware", "informatica",
        "infraestrutura de ti", "suporte de ti", "suporte tecnico de informatica",
        "desenvolvimento de sistema", "desenvolvimento de software",
        "servicos de ti", "servicos de tecnologia",
    ]),
    ("Saúde", [
        "servicos de saude", "servico de saude", "atendimento medico",
        "atendimento hospitalar", "atendimento ambulatorial", "exame",
        "laboratorio", "assistencia medica", "assistencia a saude",
        "odontologico", "fisioterapia", "enfermagem", "medico",
    ]),
    ("Limpeza e conservação", [
        "limpeza", "conservacao", "higienizacao", "asseio", "jardinagem",
        "servicos gerais",
    ]),
    ("Vigilância e segurança", [
        "vigilancia", "seguranca patrimonial", "seguranca desarmada",
        "seguranca armada", "monitoramento eletronico", "controle de acesso",
    ]),
    ("Manutenção", [
        "manutencao", "reparo", "conserto", "assistencia tecnica",
        "manutencao preventiva", "manutencao corretiva",
    ]),
    ("Transporte e logística", [
        "transporte", "frete", "logistica", "motorista", "locacao de veiculos",
        "locacao de veiculo", "servico de transporte",
    ]),
    ("Engenharia e serviços técnicos", [
        "engenharia", "obra de engenharia", "projeto tecnico", "laudo",
        "inspecao", "vistoria", "calibracao", "levantamento tecnico",
    ]),
    ("Consultoria e assessoria", [
        "consultoria", "assessoria", "consultoria tecnica", "assessoria tecnica",
        "apoio tecnico especializado",
    ]),
    ("Comunicação e publicidade", [
        "publicidade", "propaganda", "comunicacao", "divulgacao",
        "marketing", "imprensa",
    ]),
    ("Capacitação e treinamento", [
        "treinamento", "capacitacao", "curso", "formacao profissional",
        "instrucao",
    ]),
    ("Locação", ["locacao", "aluguel"]),
]


def normalizar_texto(texto: object) -> str:
    """Padroniza o texto para comparação com as palavras-chave."""
    if pd.isna(texto):
        return ""
    texto = unicodedata.normalize("NFKD", str(texto).lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r"[^a-z0-9\s]", " ", texto)
    return re.sub(r"\s+", " ", texto).strip()


def detectar_tipo(texto: str) -> str:
    tem_servico = any(p in texto for p in INDICADORES_SERVICO)
    tem_bem = any(p in texto for p in INDICADORES_BENS)

    if tem_servico and not tem_bem:
        return "servico"
    if tem_servico and tem_bem:
        if re.search(
            r"\b(prestacao|servico|servicos|manutencao|vigilancia|limpeza|consultoria|assessoria)\b",
            texto,
        ):
            return "servico"
        return "indefinido"
    if tem_bem:
        return "nao_servico"
    return "indefinido"


def classificar_categoria(texto: str) -> str:
    for categoria, palavras in REGRAS_CATEGORIA:
        if any(p in texto for p in palavras):
            return categoria
    return "Outros serviços"


def carregar_bases() -> pd.DataFrame:
    frames = []
    for periodo, caminho in PERIOD_FILES.items():
        if not caminho.exists():
            raise FileNotFoundError(
                f"Arquivo não encontrado: {caminho}. "
                "Mantenha os Parquet na raiz do repositório."
            )
        frame = pd.read_parquet(caminho).copy()
        frame["periodo"] = periodo
        frames.append(frame)

    dados = pd.concat(frames, ignore_index=True)
    obrigatorias = {"objetoCompra", "periodo"}
    ausentes = obrigatorias.difference(dados.columns)
    if ausentes:
        raise ValueError(f"Colunas obrigatórias ausentes: {sorted(ausentes)}")

    dados["objeto_normalizado"] = dados["objetoCompra"].apply(normalizar_texto)
    dados["tipo_objeto"] = dados["objeto_normalizado"].apply(detectar_tipo)
    dados["categoria_servico"] = "Não aplicável"

    mascara_servico = dados["tipo_objeto"].eq("servico")
    dados.loc[mascara_servico, "categoria_servico"] = (
        dados.loc[mascara_servico, "objeto_normalizado"].apply(classificar_categoria)
    )

    if "dataPublicacaoPncp" in dados.columns:
        dados["dataPublicacaoPncp"] = pd.to_datetime(
            dados["dataPublicacaoPncp"], errors="coerce"
        )
    for coluna in ["valorTotalEstimado", "valorTotalHomologado"]:
        if coluna in dados.columns:
            dados[coluna] = pd.to_numeric(dados[coluna], errors="coerce")

    return dados


def exportar(dados: pd.DataFrame) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    colunas_fato = [
        "idCompra", "numeroCompra", "periodo", "dataPublicacaoPncp",
        "modalidadeNome", "orgaoEntidadeRazaoSocial", "unidadeOrgaoNomeUnidade",
        "unidadeOrgaoMunicipioNome", "objetoCompra", "tipo_objeto",
        "categoria_servico", "valorTotalEstimado", "valorTotalHomologado", "srp",
    ]
    fato = dados[[c for c in colunas_fato if c in dados.columns]].copy()
    fato.to_csv(OUTPUT_DIR / "fato_contratacoes.csv", index=False, encoding="utf-8-sig")

    servicos = dados[dados["tipo_objeto"].eq("servico")].copy()
    resumo_categoria = (
        servicos.groupby(["periodo", "categoria_servico"])
        .size().rename("quantidade").reset_index()
    )
    totais_servico = servicos.groupby("periodo").size().rename("total_servicos")
    resumo_categoria = resumo_categoria.merge(totais_servico, on="periodo", how="left")
    resumo_categoria["participacao"] = (
        resumo_categoria["quantidade"] / resumo_categoria["total_servicos"]
    )
    resumo_categoria.to_csv(
        OUTPUT_DIR / "resumo_categorias.csv", index=False, encoding="utf-8-sig"
    )

    resumo_periodos = (
        dados.groupby(["periodo", "tipo_objeto"]).size()
        .unstack(fill_value=0).reset_index()
    )
    for coluna in ["servico", "nao_servico", "indefinido"]:
        if coluna not in resumo_periodos.columns:
            resumo_periodos[coluna] = 0
    resumo_periodos["total_registros"] = (
        resumo_periodos[["servico", "nao_servico", "indefinido"]].sum(axis=1)
    )
    resumo_periodos["participacao_servicos"] = (
        resumo_periodos["servico"] / resumo_periodos["total_registros"]
    )
    resumo_periodos.to_csv(
        OUTPUT_DIR / "resumo_periodos.csv", index=False, encoding="utf-8-sig"
    )

    stopwords = {
        "a", "o", "as", "os", "de", "da", "do", "das", "dos", "e", "em",
        "para", "por", "com", "um", "uma", "no", "na", "nos", "nas",
        "ao", "aos", "que", "se", "ser", "ou", "entre", "sobre",
        "conforme", "mediante", "atraves", "contratacao", "contratacoes",
        "servico", "servicos",
    }
    termos = []
    for periodo, grupo in servicos.groupby("periodo"):
        tokens = (
            grupo["objeto_normalizado"].fillna("").str.split().explode()
        )
        tokens = tokens[tokens.str.len().ge(3) & ~tokens.isin(stopwords)]
        frequencias = tokens.value_counts().head(30)
        termos.extend(
            {"periodo": periodo, "termo": termo, "frequencia": int(qtd)}
            for termo, qtd in frequencias.items()
        )
    pd.DataFrame(termos).to_csv(
        OUTPUT_DIR / "frequencia_termos.csv", index=False, encoding="utf-8-sig"
    )

    print(f"Arquivos exportados para: {OUTPUT_DIR}")
    print(f"Registros totais: {len(dados):,}")
    print(f"Serviços identificados: {len(servicos):,}")
    print(f"Indefinidos: {(dados['tipo_objeto'] == 'indefinido').sum():,}")


if __name__ == "__main__":
    exportar(carregar_bases())
