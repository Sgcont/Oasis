    acidentes["hospital_mais_proximo"] = unidade_mais_proxima["nome_hospital"]
    acidentes["tipo_unidade_mais_proxima"] = unidade_mais_proxima["ds_tipo_unidade"]
    acidentes["municipio_hospital"] = unidade_mais_proxima["municipio"].fillna("-")
    acidentes["hospital_latitude"] = unidade_mais_proxima["latitude"].to_numpy()
    acidentes["hospital_longitude"] = unidade_mais_proxima["longitude"].to_numpy()
    return acidentes


GRUPOS_RODOVIAS = {
    "Principais": ["BR-101", "BR-116", "BR-040"],
    "Regionais": ["BR-393", "BR-493", "BR-465", "BR-356"],
    "Trechos curtos": ["BR-495", "BR-354", "BR-485"],
}

DESCRICAO_UNIDADES = {
    "HOSPITAL GERAL": ("Hospital geral", "Atende várias especialidades e tem internação."),
    "HOSPITAL ESPECIALIZADO": (
        "Hospital especializado",
        "Focado em uma área (ex.: ortopedia, cardiologia, trauma).",
    ),
    "PRONTO SOCORRO GERAL": ("Pronto-socorro geral", "Urgência e emergência de qualquer tipo."),
    "PRONTO SOCORRO ESPECIALIZADO": (
        "Pronto-socorro especializado",
        "Urgência e emergência de uma área específica.",
    ),
    "PRONTO ATENDIMENTO": (
        "Pronto atendimento (UPA)",
        "Casos de urgência de média complexidade, sem internação longa.",
    ),
    "HOSPITAL/DIA - ISOLADO": (
        "Hospital-dia",
        "Cirurgias e procedimentos sem pernoite. Não atende emergência.",
    ),
}
GRUPOS_UNIDADES = {
    "Hospitais": ["HOSPITAL GERAL", "HOSPITAL ESPECIALIZADO"],
    "Urgência e emergência": [
        "PRONTO SOCORRO GERAL",
        "PRONTO SOCORRO ESPECIALIZADO",
        "PRONTO ATENDIMENTO",
    ],
    "Outros": ["HOSPITAL/DIA - ISOLADO"],
}


def filtros_sidebar(df):
    """Filtros compartilhados pelas páginas Mapa, Análises e Distância das unidades."""
    st.sidebar.header("Filtros de pesquisa")

    # O filtro permite comparar 2025 inteiro com 2026 (01/01 a 31/07).
    anos_disponiveis = sorted(
        int(ano) for ano in df["ano"].dropna().unique()
    )
    anos_selecionados = st.sidebar.multiselect(
        "Ano dos acidentes",
        options=anos_disponiveis,
        default=anos_disponiveis,
        format_func=lambda ano: str(ano),
        help="Selecione 2025, 2026 ou os dois períodos.",
    )
    df = df[df["ano"].isin(anos_selecionados)].copy()
