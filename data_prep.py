"""
Prepara os dados do Projeto Oasis.

Fontes:
- PRF, Acidentes 2025 agrupados por ocorrência.
- PRF, Acidentes 2026 agrupados por ocorrência.
- CNES/DATASUS: arquivo cnes_ativo_esp_RJ.csv já presente na pasta.

Saídas:
- datatran_rj_2025_2026.csv
- cnes_ativo_esp_RJ_servicos.csv

Os campos da base de acidentes seguem as 33 colunas usadas pelo Oasis.
"""

from io import BytesIO
from pathlib import Path
import re
import zipfile

import pandas as pd
import requests


PASTA = Path(__file__).parent

# IDs dos arquivos vinculados na página oficial de Dados Abertos da PRF.
ARQUIVOS_PRF = {
    2025: "1-G3MdmHBt6CprDwcW99xxC4BZ2DU5ryR",
    2026: "1A3IirNm0AzRaSosA1IS94DOVmvKsn0Ol",
}

URL_PAGINA_PRF = (
    "https://www.gov.br/prf/pt-br/acesso-a-informacao/"
    "dados-abertos/dados-abertos-da-prf"
)

COLUNAS = [
    "id",
    "data_inversa",
    "dia_semana",
    "horario",
    "uf",
    "br",
    "km",
    "municipio",
    "causa_acidente",
    "tipo_acidente",
    "classificacao_acidente",
    "fase_dia",
    "sentido_via",
    "condicao_metereologica",
    "tipo_pista",
    "tracado_via",
    "uso_solo",
    "pessoas",
    "mortos",
    "feridos_leves",
    "feridos_graves",
    "ilesos",
    "ignorados",
    "feridos",
    "veiculos",
    "latitude",
    "longitude",
    "regional",
    "delegacia",
    "uop",
    "nome_corredor",
    "hora",
    "total_feridos",
]

TIPOS_CNES = {
    "HOSPITAL GERAL",
    "HOSPITAL ESPECIALIZADO",
    "PRONTO SOCORRO GERAL",
    "PRONTO SOCORRO ESPECIALIZADO",
    "PRONTO ATENDIMENTO",
    "HOSPITAL/DIA - ISOLADO",
}

COLUNAS_CNES = [
    "no_fantasia",
    "no_razao_social",
    "ds_tipo_unidade",
    "municipio",
    "lat",
    "long",
    "no_bairro",
    "no_logradouro",
    "nu_endereco",
]


def baixar_zip_google_drive(file_id):
    """Baixa um ZIP do Google Drive, inclusive quando há tela de confirmação."""
    sessao = requests.Session()
    url = "https://drive.google.com/uc"
    params = {"export": "download", "id": file_id}

    resposta = sessao.get(url, params=params, timeout=180)
    resposta.raise_for_status()

    token = next(
        (
            cookie.value
            for cookie in sessao.cookies
            if cookie.name.startswith("download_warning")
        ),
        None,
    )

    if not token and "text/html" in resposta.headers.get("Content-Type", ""):
        encontrados = re.findall(r"confirm=([0-9A-Za-z_]+)", resposta.text)
        if encontrados:
            token = encontrados[0]

    if token:
        params["confirm"] = token
        resposta = sessao.get(url, params=params, timeout=180)
        resposta.raise_for_status()

    conteudo = resposta.content
    if not zipfile.is_zipfile(BytesIO(conteudo)):
        raise RuntimeError(
            "O Google Drive não retornou um ZIP válido. "
            "Abra o link oficial da PRF e confira se o arquivo continua disponível."
        )

    return conteudo


def ler_csv_do_zip(conteudo):
    """Lê o primeiro CSV existente dentro do ZIP da PRF."""
    with zipfile.ZipFile(BytesIO(conteudo)) as arquivo_zip:
        csvs = [
            nome
            for nome in arquivo_zip.namelist()
            if nome.lower().endswith(".csv") and not nome.startswith("__MACOSX/")
        ]

        if not csvs:
            raise RuntimeError("O ZIP baixado não contém um arquivo CSV.")

        with arquivo_zip.open(csvs[0]) as arquivo:
            return pd.read_csv(
                arquivo,
                sep=";",
                encoding="latin1",
                low_memory=False,
            )


def preparar_acidentes(ano, data_inicio, data_fim):
    print(f"Baixando acidentes da PRF de {ano}...")
    zip_bytes = baixar_zip_google_drive(ARQUIVOS_PRF[ano])
    df = ler_csv_do_zip(zip_bytes)

    df["uf"] = df["uf"].astype(str).str.strip().str.upper()
    df["data_inversa"] = pd.to_datetime(df["data_inversa"], errors="coerce")

    br_num = pd.to_numeric(
        df["br"].astype(str).str.replace(",", ".", regex=False),
        errors="coerce",
    )

    inicio = pd.Timestamp(data_inicio)
    fim = pd.Timestamp(data_fim)

    df = df[
        (df["uf"] == "RJ")
        & br_num.notna()
        & (br_num > 0)
        & df["data_inversa"].between(inicio, fim)
    ].copy()

    df["br"] = br_num.loc[df.index]
    df["km"] = pd.to_numeric(
        df["km"].astype(str).str.replace(",", ".", regex=False),
        errors="coerce",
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
    print(f"Arquivo gerado: {destino.name}")


def main():
    df_2025 = preparar_acidentes(
        2025,
        "2025-01-01",
        "2025-12-31",
    )
    df_2026 = preparar_acidentes(
        2026,
        "2026-01-01",
        "2026-07-31",
    )

    df = pd.concat([df_2025, df_2026], ignore_index=True)
    df = df.drop_duplicates(subset=["id"], keep="first")
    df = df.sort_values(["data_inversa", "id"], kind="stable").reset_index(drop=True)

    destino = PASTA / "datatran_rj_2025_2026.csv"
    df.to_csv(destino, index=False, encoding="utf-8-sig")

    print("\nBase de acidentes gerada:")
    print(f"2025: {len(df_2025):,} ocorrências".replace(",", "."))
    print(f"2026 (01/01 a 31/07): {len(df_2026):,} ocorrências".replace(",", "."))
    print(f"Total: {len(df):,} ocorrências".replace(",", "."))
    print(f"Período: {df['data_inversa'].min()} a {df['data_inversa'].max()}")
    print(f"Colunas: {len(df.columns)}")
    print(f"Arquivo: {destino.name}")

    preparar_cnes()


if __name__ == "__main__":
    main()
