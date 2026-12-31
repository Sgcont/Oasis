    )
    df["latitude"] = pd.to_numeric(
        df["latitude"].astype(str).str.replace(",", ".", regex=False),
        errors="coerce",
    )
    df["longitude"] = pd.to_numeric(
        df["longitude"].astype(str).str.replace(",", ".", regex=False),
        errors="coerce",
    )

    df["nome_corredor"] = (
        "BR-" + df["br"].fillna(0).astype(int).astype(str).str.zfill(3)
    )
    df["hora"] = pd.to_datetime(
        df["horario"], format="%H:%M:%S", errors="coerce"
    ).dt.hour

    leves = pd.to_numeric(df["feridos_leves"], errors="coerce").fillna(0)
    graves = pd.to_numeric(df["feridos_graves"], errors="coerce").fillna(0)
    df["total_feridos"] = leves + graves

    # Padroniza a ordem e o conjunto de colunas entre os dois anos.
    for coluna in COLUNAS:
        if coluna not in df.columns:
            df[coluna] = pd.NA

    df["data_inversa"] = df["data_inversa"].dt.strftime("%Y-%m-%d")
    return df[COLUNAS].copy()


def preparar_cnes():
    origem = PASTA / "cnes_ativo_esp_RJ.csv"
    if not origem.exists():
        raise FileNotFoundError(
            "Não encontrei cnes_ativo_esp_RJ.csv. "
            "Mantenha o arquivo original do CNES na pasta do projeto."
        )

    print("Filtrando a base CNES para hospitais e serviços de urgência...")
    df = pd.read_csv(
        origem,
        sep=None,
        engine="python",
        encoding="latin1",
        low_memory=False,
    )

    nome = (
        df["no_fantasia"]
        .fillna(df["no_razao_social"])
        .fillna("Unidade sem nome informado")
    )
    eh_upa = nome.str.contains(r"\bUPA\b", case=False, regex=True)
    df.loc[eh_upa, "ds_tipo_unidade"] = "PRONTO ATENDIMENTO"

    df = df[df["ds_tipo_unidade"].isin(TIPOS_CNES)].copy()
    df = df[COLUNAS_CNES].copy()

    destino = PASTA / "cnes_ativo_esp_RJ_servicos.csv"
    df.to_csv(destino, index=False, encoding="utf-8-sig")
    print(f"Unidades CNES selecionadas: {len(df):,}".replace(",", "."))
