# -*- coding: utf-8 -*-
"""
Suíte de testes automatizados do projeto ECO-SOF.
Valida:
  - Integridade das bases públicas saneadas (0 PII)
  - Reconciliação matemática Micro e Macro
  - Travas de proteção às políticas públicas
  - Existência de todos os entregáveis
"""

import json
import sys
import unittest
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.agents.agente_revisor import executar_agente_revisor


class TestEcoSofIntegridade(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.parecer = executar_agente_revisor(ROOT)
        with open(ROOT / "data" / "outputs" / "sumario_executivo_ecosop.json", "r", encoding="utf-8") as f:
            cls.sumario = json.load(f)

    def test_parecer_revisor_aprovado(self) -> None:
        self.assertEqual(self.parecer["parecer_final"], "APROVADO")
        self.assertEqual(self.parecer["checks_aprovados"], self.parecer["total_checks"])

    def test_sem_dupla_contagem_entre_sispp_e_sisrp(self) -> None:
        mk = self.sumario["micro_kpis"]
        self.assertAlmostEqual(
            mk["sispp_gasto_brl"] + mk["sisrp_gasto_brl"],
            mk["gasto_total_cesta_homogenea_brl"],
            places=1,
        )
        self.assertAlmostEqual(
            mk["sispp_economia_conservadora_brl"] + mk["sisrp_economia_conservadora_brl"],
            mk["economia_conservadora_q3_brl"],
            places=1,
        )

    def test_protecao_empenho_intervencao_3(self) -> None:
        tri = pd.read_csv(ROOT / "data" / "outputs" / "siop_empocamento_trienal_por_uo.csv")
        eleg = tri[tri["elegivel_recalibracao"] == True]
        self.assertGreater(len(eleg), 0)
        self.assertTrue((eleg["teto_recalibrado_seguro_brl"] + 0.01 >= eleg["emp_2025"]).all())


if __name__ == "__main__":
    unittest.main()
