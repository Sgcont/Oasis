from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from riscos import LIMITE_KM_PADRAO, MIN_BATIDAS_PADRAO, TOP_N_PADRAO

PASTA = Path(__file__).parent

# Tipos de unidade do CNES que podem aparecer no mapa.
TIPOS_UNIDADES = [
    "HOSPITAL GERAL",
    "HOSPITAL ESPECIALIZADO",
    "PRONTO SOCORRO GERAL",
    "PRONTO SOCORRO ESPECIALIZADO",
    "PRONTO ATENDIMENTO",
    "HOSPITAL/DIA - ISOLADO",
]
TIPOS_PADRAO = TIPOS_UNIDADES[:-1]

# Pontos aproximados de apoio fora do RJ, perto das divisas estaduais.
APOIO_FORA_RJ = [
    ("Juiz de Fora (MG)", -21.7642, -43.3503),
    ("Além Paraíba (MG)", -21.8878, -42.7092),
    ("Leopoldina (MG)", -21.5322, -42.6435),
    ("Cataguases (MG)", -21.3892, -42.6967),
    ("Muriaé (MG)", -21.1306, -42.3664),
    ("Caxambu (MG)", -21.9778, -44.9339),
    ("Cachoeiro de Itapemirim (ES)", -20.8489, -41.1129),
    ("Mimoso do Sul (ES)", -21.0636, -41.3622),
    ("Queluz (SP)", -22.5330, -44.7781),
    ("Cruzeiro (SP)", -22.5736, -44.9686),
    ("Lorena (SP)", -22.7306, -45.1244),
    ("Ubatuba (SP)", -23.4339, -45.0711),
    ("Bananal (SP)", -22.6828, -44.3253),
    ("Areias (SP)", -22.5786, -44.7003),
    ("Itamonte (MG)", -22.2850, -44.8683),
    ("Bocaina de Minas (MG)", -22.1481, -44.4186),
    ("Santa Rita de Jacutinga (MG)", -22.1469, -44.0956),
    ("Passa Vinte (MG)", -22.2078, -44.2478),
    ("Rio Preto (MG)", -22.0847, -43.8269),
    ("Simão Pereira (MG)", -21.9547, -43.3053),
    ("Mar de Espanha (MG)", -21.8708, -43.0108),
    ("Volta Grande (MG)", -21.7667, -42.5417),
    ("Pirapetinga (MG)", -21.6514, -42.3436),
    ("Palma (MG)", -21.3700, -42.3200),
    ("Patrocínio do Muriaé (MG)", -21.1547, -42.2128),
    ("Antônio Prado de Minas (MG)", -20.8900, -42.1000),
    ("Tombos (MG)", -20.9061, -42.0286),
    ("São José do Calçado (ES)", -21.0231, -41.6511),
