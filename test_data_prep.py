import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

import data_prep


class PrepararCnesTests(unittest.TestCase):
    def test_le_csv_com_separador_detectado_e_filtra_servicos(self):
        conteudo = (
            "no_fantasia,no_razao_social,ds_tipo_unidade,municipio,lat,long,"
            "no_bairro,no_logradouro,nu_endereco\n"
            "UPA Central,,CLINICA,Rio de Janeiro,-22.9,-43.2,Centro,Rua A,1\n"
            "Hospital Azul,,HOSPITAL GERAL,Rio de Janeiro,-22.8,-43.1,"
            "Centro,Rua B,2\n"
            "Farmácia Popular,,FARMACIA,Rio de Janeiro,-22.7,-43.0,"
            "Centro,Rua C,3\n"
        )

        with tempfile.TemporaryDirectory() as pasta:
            Path(pasta, "cnes_ativo_esp_RJ.csv").write_text(
                conteudo, encoding="latin1"
            )
            with patch.object(data_prep, "PASTA", Path(pasta)):
                data_prep.preparar_cnes()

            resultado = pd.read_csv(
                Path(pasta, "cnes_ativo_esp_RJ_servicos.csv"),
                encoding="utf-8-sig",
            )

        self.assertEqual(
            resultado["ds_tipo_unidade"].tolist(),
            ["PRONTO ATENDIMENTO", "HOSPITAL GERAL"],
        )


if __name__ == "__main__":
    unittest.main()
