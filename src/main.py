# -*- coding: utf-8 -*-
"""
ECO-SOF — Orquestrador Principal da Arquitetura Multiagentes Especialistas
Executa sequencialmente os 6 agentes especialistas:
  1. AgenteOrçamento (agente_orcamento.py)
  2. AgenteColeta (agente_coleta.ps1 — opcional via --coletar para re-coleta ao vivo)
  3. AgenteLGPD (agente_lgpd.py)
  4. AgenteAnalistaIA (agente_analise.py)
  5. AgenteVisualizacao (agente_visualizacao.py)
  6. AgenteRevisor (agente_revisor.py)
"""

from __future__ import annotations
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.agents.agente_orcamento import executar_agente_orcamento
from src.agents.agente_lgpd import executar_agente_lgpd
from src.agents.agente_analise import executar_agente_analise


def main() -> int:
    parser = argparse.ArgumentParser(
        description="ECO-SOF — Pipeline Multiagentes Especialistas (Prêmio SOF)"
    )
    parser.add_argument(
        "--coletar",
        action="store_true",
        help="Executa coleta ao vivo nas APIs oficiais SIOP SPARQL e Compras.gov.br (requer internet).",
    )
    parser.add_argument(
        "--pular-lgpd",
        action="store_true",
        help="Pula re-saneamento LGPD quando o arquivo bruto local não estiver presente (modo reprodução pública).",
    )
    args = parser.parse_args()

    print("=== [ECO-SOF] Iniciando Pipeline Multiagentes Especialistas ===")

    # Agente 1: Arquiteto Orçamentário
    r1 = executar_agente_orcamento(ROOT / "data" / "metadata")
    print(f"[1/6] AgenteOrçamento: {r1['status']} ({r1['total_itens_catmat']} itens CATMAT)")

    # Agente 2: Coleta de Dados Abertos (opcional em reprodução offline)
    if args.coletar:
        ps1 = ROOT / "src" / "agents" / "agente_coleta.ps1"
        cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1)]
        subprocess.run(cmd, check=True)
        print("[2/6] AgenteColeta: OK (coleta ao vivo concluída)")
    else:
        print("[2/6] AgenteColeta: pulado (usando dados já coletados; use --coletar para atualizar via API)")

    # Agente 3: Guardião LGPD & Segurança
    raw_compras = ROOT / "data" / "raw" / "compras_pesquisa_preco_bruto_nao_publicar.json"
    if not args.pular_lgpd and raw_compras.exists():
        r3 = executar_agente_lgpd(ROOT)
        print(f"[3/6] AgenteLGPD: {r3['parecer_lgpd']}")
    else:
        print("[3/6] AgenteLGPD: usando bases públicas já saneadas em data/processed/ (modo reprodução)")

    # Agente 4: Cientista de Dados & IA Explicável
    r4 = executar_agente_analise(ROOT)
    print(
        f"[4/6] AgenteAnalistaIA: OK | Micro Econ Q3 = R$ {r4['micro_kpis']['economia_conservadora_q3_brl']:,.2f} "
        f"({r4['micro_kpis']['economia_conservadora_q3_pct']}%) | "
        f"Macro Remanejável = R$ {r4['macro_kpis']['espaco_realocavel_saldo_ocioso_brl']:,.2f}"
    )

    # Agente 5: Visualização, Infográfico e Dashboard
    try:
        from src.agents.agente_visualizacao import executar_agente_visualizacao
        r5 = executar_agente_visualizacao(ROOT)
        print(f"[5/6] AgenteVisualizacao: {r5['status']} ({len(r5['artefatos_gerados'])} artefatos)")
    except ImportError:
        print("[5/6] AgenteVisualizacao: módulo ainda não disponível")

    # Agente 6: Auditor / Revisor de Integridade
    try:
        from src.agents.agente_revisor import executar_agente_revisor
        r6 = executar_agente_revisor(ROOT)
        print(f"[6/6] AgenteRevisor: {r6['parecer_final']} ({r6['checks_aprovados']}/{r6['total_checks']} verificações)")
        if r6["parecer_final"] != "APROVADO":
            return 2
    except ImportError:
        print("[6/6] AgenteRevisor: módulo ainda não disponível")

    print("=== [ECO-SOF] Pipeline concluído com sucesso! ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
