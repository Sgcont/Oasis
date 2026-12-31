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
