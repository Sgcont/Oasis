    df["longitude"] = pd.to_numeric(df["long"], errors="coerce")
    df = df.dropna(subset=["latitude", "longitude"])
    df["fora_rj"] = False

    apoio = pd.DataFrame(APOIO_FORA_RJ, columns=["municipio", "latitude", "longitude"])
    apoio["nome_hospital"] = "Rede de saúde de " + apoio["municipio"] + " (ponto aproximado)"
    apoio["ds_tipo_unidade"] = "HOSPITAL GERAL"
    apoio["fora_rj"] = True

    return pd.concat([df, apoio], ignore_index=True, sort=False)


@st.cache_data
def acidentes_com_hospital_mais_proximo(acidentes, hospitais):
    """Associa cada acidente à unidade mais próxima pela distância geodésica em linha reta."""
    acidentes = acidentes.dropna(subset=["latitude", "longitude"]).copy().reset_index(drop=True)
    hospitais = hospitais.dropna(subset=["latitude", "longitude"]).copy().reset_index(drop=True)

    lat_acidentes = np.radians(acidentes["latitude"].to_numpy(dtype=float))
    lon_acidentes = np.radians(acidentes["longitude"].to_numpy(dtype=float))
    lat_hospitais = np.radians(hospitais["latitude"].to_numpy(dtype=float))
    lon_hospitais = np.radians(hospitais["longitude"].to_numpy(dtype=float))
    indices_hospital = np.empty(len(acidentes), dtype=int)
    distancias_km = np.empty(len(acidentes), dtype=float)

    # Blocos pequenos para evitar matrizes grandes em celulares com pouca memória.
    for inicio in range(0, len(acidentes), 256):
        fim = min(inicio + 256, len(acidentes))
        delta_lat = lat_hospitais[None, :] - lat_acidentes[inicio:fim, None]
        delta_lon = lon_hospitais[None, :] - lon_acidentes[inicio:fim, None]
        haversine = (
            np.sin(delta_lat / 2) ** 2
            + np.cos(lat_acidentes[inicio:fim, None])
            * np.cos(lat_hospitais[None, :])
            * np.sin(delta_lon / 2) ** 2
        )
        distancias = 2 * 6371 * np.arcsin(np.sqrt(np.clip(haversine, 0, 1)))
        indices_hospital[inicio:fim] = distancias.argmin(axis=1)
        distancias_km[inicio:fim] = distancias.min(axis=1)

    unidade_mais_proxima = hospitais.iloc[indices_hospital].reset_index(drop=True)
    acidentes["distancia_hospital_km"] = distancias_km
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
