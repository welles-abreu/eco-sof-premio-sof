# -*- coding: utf-8 -*-
"""
ECO-SOF — Agente 1: Arquiteto Orçamentário & Especialista SOF
Define o escopo orçamentário (Ação 2000 - Administração da Unidade, GND 3 - Outras
Despesas Correntes, Elemento 30 - Material de Consumo), a cesta padronizada CATMAT
de insumos administrativos de alto giro e as travas metodológicas de proteção aos
programas finalísticos de governo.
"""

from __future__ import annotations
import json
from pathlib import Path
from typing import Dict, Any, List


CESTA_CATMAT: List[Dict[str, Any]] = [
    {
        "codigo_catmat": "461889",
        "nome_curto": "Papel A4 75g Alvura Superior",
        "grupo_custeio": "Expediente",
        "unidade_alvo_preferencial": "EMB",
        "justificativa": "Insumo administrativo universal de altíssimo giro em praticamente todas as UOs federais.",
    },
    {
        "codigo_catmat": "461828",
        "nome_curto": "Papel A4 75g pH Alcalino",
        "grupo_custeio": "Expediente",
        "unidade_alvo_preferencial": "EMB",
        "justificativa": "Segunda especificação mais comprada de papel sulfite A4 na Administração Pública Federal.",
    },
    {
        "codigo_catmat": "463581",
        "nome_curto": "Café Torrado Moído Superior (Vácuo)",
        "grupo_custeio": "Copa e Cozinha",
        "unidade_alvo_preferencial": "PCT",
        "justificativa": "Item padronizado de custeio de suporte administrativo sem impacto finalístico.",
    },
    {
        "codigo_catmat": "606523",
        "nome_curto": "Café Torrado Moído Tipo Único",
        "grupo_custeio": "Copa e Cozinha",
        "unidade_alvo_preferencial": "PCT",
        "justificativa": "Especificação complementar de café padronizado no CATMAT federal.",
    },
    {
        "codigo_catmat": "445485",
        "nome_curto": "Água Mineral Sem Gás (Retornável)",
        "grupo_custeio": "Copa e Cozinha",
        "unidade_alvo_preferencial": "GAR",
        "justificativa": "Item de altíssima frequência de compra descentralizada em todas as UFs.",
    },
    {
        "codigo_catmat": "463996",
        "nome_curto": "Açúcar Refinado Branco",
        "grupo_custeio": "Copa e Cozinha",
        "unidade_alvo_preferencial": "PCT",
        "justificativa": "Insumo homogêneo de baixo risco técnico e ampla oferta competitiva.",
    },
    {
        "codigo_catmat": "419219",
        "nome_curto": "Copo Descartável 200ml ABNT",
        "grupo_custeio": "Copa e Cozinha",
        "unidade_alvo_preferencial": "PCT",
        "justificativa": "Item com especificação técnica normatizada (ABNT NBR 14865), facilitando comparabilidade.",
    },
    {
        "codigo_catmat": "396196",
        "nome_curto": "Desinfetante Quaternário Amônio 50%",
        "grupo_custeio": "Higiene e Limpeza",
        "unidade_alvo_preferencial": "L",
        "justificativa": "Insumo de higienização predial e institucional com alta variabilidade regional de preço.",
    },
    {
        "codigo_catmat": "481018",
        "nome_curto": "Esponja de Limpeza Lã de Aço",
        "grupo_custeio": "Higiene e Limpeza",
        "unidade_alvo_preferencial": "PCT",
        "justificativa": "Material de limpeza padronizado de baixo valor unitário, sensível à fragmentação de compras.",
    },
]


REGRAS_ORCAMENTARIAS: Dict[str, Any] = {
    "projeto": "ECO-SOF — Radar Inteligente de Eficiência do Custeio Administrativo",
    "premio_alvo": "Prêmio SOF — Categoria Soluções em Dados Orçamentários (SOF/MPO & ENAP)",
    "principio_inegociavel": (
        "Preservação integral das políticas públicas finalísticas: nenhuma intervenção "
        "reduz quantidade física adquirida de insumos nem corta dotações abaixo da "
        "execução histórica real acrescida de margem de segurança."
    ),
    "escopo_macro_siop": {
        "acao": "2000",
        "acao_descricao": "Administração da Unidade (despesa-meio administrativa)",
        "gnd": "3",
        "gnd_descricao": "Outras Despesas Correntes (Custeio)",
        "elemento_foco": "30",
        "elemento_descricao": "Material de Consumo",
        "exercicios_fechados": [2023, 2024, 2025],
        "exercicio_corrente": 2026,
        "endpoint_sparql": "https://www1.siop.planejamento.gov.br/sparql/",
        "vocabulario": "http://vocab.e.gov.br/2013/09/loa#",
    },
    "escopo_micro_compras": {
        "esfera": "F",
        "esfera_descricao": "Federal",
        "endpoint_api": "https://dadosabertos.compras.gov.br/modulo-pesquisa-preco/1_consultarMaterial",
        "janela_temporal_minima": "2024-01-01",
        "cesta_catmat": CESTA_CATMAT,
    },
    "parametros_intervencoes": {
        "intervencao_1_convergencia_precos": {
            "nome": "Trava de Referência Interquartil & Adesão a Atas Centralizadas (Lei nº 14.133/2021)",
            "cenario_conservador": "Convergir apenas compras acima do 3º quartil (Q3) para a Mediana da mesma unidade/capacidade homogênea.",
            "cenario_moderado": "Convergir compras acima da Mediana para a Mediana (limitada à mesma unidade/capacidade homogênea).",
            "protecao_politica": "Mantém 100% da quantidade física comprada em cada órgão/UASG.",
        },
        "intervencao_2_consolidacao_escala": {
            "nome": "Consolidação Semestral de Microcompras por UF/Órgão (Ganho de Escala)",
            "descricao": "Agrupar compras de baixo volume (abaixo da mediana de quantidade do item) em registros de preços compartilhados por UF, capturando o diferencial mediano de preço observado entre lotes pequenos e lotes médios/grandes.",
            "protecao_politica": "Atende 100% da demanda das UASGs com redução de custo unitário e custo processual.",
        },
        "intervencao_3_remanejamento_credito_ocioso": {
            "nome": "Remanejamento Tempestivo de Crédito Nunca Empenhado na Ação 2000 (GND 3)",
            "criterio_elegibilidade": "UOs com saldo nunca empenhado (Dotação Atualizada - Empenhado) >= R$ 1.000.000 em pelo menos 2 dos 3 exercícios fechados (2023–2025) e saldo > 0 em 2025.",
            "formula_remanejamento": "90% do saldo nunca empenhado de 2025 (preserva 100% do empenhado, 100% dos Restos a Pagar e 10% do saldo como margem de segurança).",
            "margem_seguranca_pct": 10.0,
            "protecao_politica": "Nunca toca em valores já empenhados ou em contratos em curso (Restos a Pagar), remanejando apenas crédito ocioso que caducaria sem uso.",
        },
    },
}


def executar_agente_orcamento(output_dir: Path) -> Dict[str, Any]:
    """Salva o manifesto de especificações orçamentárias do Agente 1."""
    output_dir.mkdir(parents=True, exist_ok=True)
    out_file = output_dir / "especificacao_orcamentaria.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(REGRAS_ORCAMENTARIAS, f, ensure_ascii=False, indent=2)
    return {
        "agente": "agente_orcamento",
        "status": "OK",
        "arquivo_saida": str(out_file),
        "total_itens_catmat": len(CESTA_CATMAT),
        "exercicios_siop": REGRAS_ORCAMENTARIAS["escopo_macro_siop"]["exercicios_fechados"]
        + [REGRAS_ORCAMENTARIAS["escopo_macro_siop"]["exercicio_corrente"]],
    }


if __name__ == "__main__":
    base = Path(__file__).resolve().parents[2]
    res = executar_agente_orcamento(base / "data" / "metadata")
    print(json.dumps(res, ensure_ascii=False, indent=2))
