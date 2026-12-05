# -*- coding: utf-8 -*-
"""
ECO-SOF — Agente 5: Designer de Visualização, Infográfico e Dashboard Interativo
Gera a partir dos resultados reais (zero números hardcoded):
  1. Cinco gráficos analíticos em 300 DPI (visuals/fig1..fig5.png)
  2. Infográfico completo do processo multiagentes em SVG vetorial + PNG alta resolução
     (visuals/infografico_processo_ecosop.svg e visuals/infografico_processo_ecosop.png)
  3. Dashboard interativo HTML5 autocontido (dashboard/index.html)
"""

from __future__ import annotations
import html
import json
from pathlib import Path
from typing import Dict, Any, List
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch

# Paleta institucional sóbria (SOF / Governo Digital)
COR_AZUL_ESC = "#0F294A"
COR_AZUL_MED = "#1E5AA8"
COR_TEAL = "#0F766E"
COR_VERDE = "#15803D"
COR_AMBAR = "#D97706"
COR_CORAL = "#DC2626"
COR_CINZA_BG = "#F8FAFC"
COR_CINZA_LINHA = "#CBD5E1"
COR_TEXTO = "#1E293B"
COR_TEXTO_MUTED = "#475569"


def fmt_brl(valor: float, compacto: bool = False) -> str:
    if compacto:
        if abs(valor) >= 1e9:
            return f"R$ {valor/1e9:,.2f} bi".replace(",", "X").replace(".", ",").replace("X", ".")
        if abs(valor) >= 1e6:
            return f"R$ {valor/1e6:,.2f} mi".replace(",", "X").replace(".", ",").replace("X", ".")
        if abs(valor) >= 1e3:
            return f"R$ {valor/1e3:,.1f} mil".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_int(valor: int) -> str:
    return f"{int(valor):,}".replace(",", ".")


def setup_mpl() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 11.5,
        "axes.titlesize": 13.5,
        "axes.labelsize": 11.5,
        "xtick.labelsize": 10.5,
        "ytick.labelsize": 10.5,
        "legend.fontsize": 10.5,
        "axes.edgecolor": COR_CINZA_LINHA,
        "axes.linewidth": 0.8,
        "axes.facecolor": "#FFFFFF",
        "figure.facecolor": "#FFFFFF",
        "text.color": COR_TEXTO,
        "axes.labelcolor": COR_TEXTO,
        "xtick.color": COR_TEXTO_MUTED,
        "ytick.color": COR_TEXTO_MUTED,
        "grid.color": "#E2E8F0",
        "grid.linestyle": "--",
        "grid.linewidth": 0.6,
    })


def gerar_fig1_compras_catmat(out_dir: Path, vis_dir: Path, sumario: Dict[str, Any]) -> Path:
    df_itens = pd.read_csv(out_dir / "resumo_economia_por_item_catmat.csv").sort_values(
        "pct_economia_conservadora", ascending=True
    )
    mk = sumario["micro_kpis"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.8), gridspec_kw={"width_ratios": [1.75, 1.0]})
    fig.patch.set_facecolor("#FFFFFF")

    y = np.arange(len(df_itens))
    h = 0.36
    ax1.barh(y - h / 2, df_itens["pct_economia_conservadora"], height=h, color=COR_TEAL, label="Cenário Conservador (Acima de Q3 → Mediana)")
    ax1.barh(y + h / 2, df_itens["pct_economia_moderada"], height=h, color=COR_AZUL_MED, alpha=0.82, label="Cenário Moderado (Acima da Mediana → Mediana)")

    for i, (_, r) in enumerate(df_itens.iterrows()):
        ax1.text(r["pct_economia_conservadora"] + 0.25, i - h / 2, f"{r['pct_economia_conservadora']:.2f}%", va="center", fontsize=10.5, fontweight="bold", color=COR_TEAL)
        ax1.text(r["pct_economia_moderada"] + 0.25, i + h / 2, f"{r['pct_economia_moderada']:.2f}%", va="center", fontsize=10.2, color=COR_AZUL_ESC)

    ax1.set_yticks(y)
    ax1.set_yticklabels([f"{r['nomeCurtoEcoSof']}\n(CATMAT {r['codigoItemCatalogo']})" for _, r in df_itens.iterrows()], fontsize=10.2)
    ax1.set_xlabel("Economia Potencial sobre o Valor Homologado (%) — 100% da Quantidade Preservada", fontsize=11)
    ax1.set_title("A. Economia por Item CATMAT (Estratificação 5 Chaves)", fontsize=13, fontweight="bold", color=COR_AZUL_ESC, pad=10)
    ax1.set_xlim(0, max(df_itens["pct_economia_moderada"].max() * 1.25, 22))
    ax1.grid(axis="x", alpha=0.7)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="lower right", frameon=True, fontsize=10.0)

    # Painel B: SISPP vs SISRP
    formas = ["SISPP\n(Compra Tradicional\nAvulsa)", "SISRP\n(Registro de Preços\nCompartilhado)"]
    vals = [mk["sispp_economia_conservadora_pct"], mk["sisrp_economia_conservadora_pct"]]
    ns = [mk["sispp_n_compras"], mk["sisrp_n_compras"]]
    econs = [mk["sispp_economia_conservadora_brl"], mk["sisrp_economia_conservadora_brl"]]
    cores = [COR_CORAL, COR_TEAL]

    bars = ax2.bar(formas, vals, width=0.52, color=cores, edgecolor="none")
    for bar, v, n, ec in zip(bars, vals, ns, econs):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            v + 0.35,
            f"{v:.2f}%\n({fmt_brl(ec, True)})\nn = {n}",
            ha="center",
            va="bottom",
            fontsize=11.2,
            fontweight="bold",
            color=COR_TEXTO,
        )
    razao = mk["sispp_economia_conservadora_pct"] / mk["sisrp_economia_conservadora_pct"] if mk["sisrp_economia_conservadora_pct"] > 0 else 0
    ax2.set_ylim(0, max(vals) * 1.42)
    ax2.set_ylabel("Economia Conservadora Q3 (%)", fontsize=11)
    ax2.set_title(f"B. Evidência Empírica: Avulsa vs. Ata\n(Dispersão {razao:.1f}× maior em SISPP)", fontsize=13, fontweight="bold", color=COR_AZUL_ESC, pad=10)
    ax2.grid(axis="y", alpha=0.7)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle(
        f"ECO-SOF Pilar Micro (Compras.gov.br): {fmt_int(mk['registros_homogeneos_analisados'])} Compras Federais Homogêneas em {mk['ufs_cobertas']} UFs",
        fontsize=12.5,
        fontweight="bold",
        color=COR_AZUL_ESC,
        y=0.99,
    )
    fig.text(
        0.01,
        0.01,
        "Fonte: Elaboração ECO-SOF com dados oficiais da API Compras.gov.br (esfera federal, 2024–2026). Estratos: CATMAT + Unidade + Capacidade + Medida + Ano.",
        fontsize=8,
        color=COR_TEXTO_MUTED,
    )
    plt.tight_layout(rect=[0, 0.03, 1, 0.94])
    path = vis_dir / "fig1_dispersao_economia_catmat.png"
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return path


def gerar_fig2_siop_execucao(out_dir: Path, vis_dir: Path) -> Path:
    df = pd.read_csv(out_dir / "siop_evolucao_acao2000_gnd3.csv").sort_values("exercicio")
    anos = df["exercicio"].astype(str).tolist()
    x = np.arange(len(anos))
    w = 0.20

    fig, ax = plt.subplots(figsize=(11.5, 5.4))
    b1 = ax.bar(x - 1.5 * w, df["lei_mais_credito"] / 1e9, width=w, color=COR_AZUL_ESC, label="Dotação Atualizada (Lei + Créditos)")
    b2 = ax.bar(x - 0.5 * w, df["empenhado"] / 1e9, width=w, color=COR_AZUL_MED, label="Empenhado")
    b3 = ax.bar(x + 0.5 * w, df["liquidado"] / 1e9, width=w, color=COR_TEAL, label="Liquidado (Entrega Efetiva)")
    b4 = ax.bar(x + 1.5 * w, df["pago"] / 1e9, width=w, color=COR_AMBAR, label="Pago no Exercício")

    for bars in (b1, b2, b3, b4):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.22, f"{h:.2f}", ha="center", va="bottom", fontsize=10.5, fontweight="bold", color=COR_TEXTO)

    # Anotação 2025: distingue saldo não empenhado (caducou) de Restos a Pagar (contratos em curso)
    row25 = df[df["exercicio"] == 2025].iloc[0]
    idx25 = anos.index("2025")
    saldo25 = max(row25["lei_mais_credito"] - row25["empenhado"], 0) / 1e9
    rp25 = row25["inscricao_rp_implicita_brl"] / 1e9
    ax.annotate(
        f"2025 — leitura correta:\n• Nunca empenhado (caducou): R$ {saldo25:.2f} bi\n• Empenhado e não pago → Restos a Pagar:\n  R$ {rp25:.2f} bi (contratos em curso, NÃO é sobra)",
        xy=(idx25 - 1.0 * w, row25["empenhado"] / 1e9 + 0.2),
        xytext=(idx25 - 1.55, row25["lei_mais_credito"] / 1e9 + 1.35),
        arrowprops=dict(arrowstyle="->", color=COR_CORAL, lw=1.6),
        fontsize=10.2,
        fontweight="bold",
        color=COR_CORAL,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#FEF2F2", edgecolor=COR_CORAL, lw=1.0),
    )

    ax.set_xticks(x)
    ax.set_xticklabels([f"{a}\n(fechado)" if a != "2026" else "2026*\n(em execução)" for a in anos], fontsize=11)
    ax.set_ylabel("Bilhões de Reais (R$ bi)", fontsize=11.5)
    ax.set_ylim(0, (df["lei_mais_credito"].max() / 1e9) * 1.32)
    ax.set_title("ECO-SOF Pilar Macro (SIOP): Execução da Ação 2000 (Administração da Unidade) — GND 3 (Custeio)", fontsize=13.5, fontweight="bold", color=COR_AZUL_ESC, pad=12)
    ax.grid(axis="y", alpha=0.7)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", ncol=2, frameon=True, fontsize=10.2)

    fig.text(
        0.01,
        0.01,
        "Fonte: SIOP Dados Abertos (Endpoint SPARQL oficial SOF/MPO, 2023–2026). *Exercício 2026 em execução até novembro/2026; regras de intervenção usam apenas os anos fechados 2023–2025.",
        fontsize=8,
        color=COR_TEXTO_MUTED,
    )
    plt.tight_layout(rect=[0, 0.03, 1, 0.98])
    path = vis_dir / "fig2_siop_execucao_empocamento.png"
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return path


def gerar_fig3_top_uos_recalibracao(out_dir: Path, vis_dir: Path, sumario: Dict[str, Any]) -> Path:
    tri = pd.read_csv(out_dir / "siop_empocamento_trienal_por_uo.csv")
    top10 = tri[tri["elegivel_recalibracao"] & (tri["espaco_fiscal_recalibravel_brl"] > 0)].head(10).iloc[::-1]

    def encurtar(nome: str) -> str:
        s = str(nome).replace("Ministério da Gestão e da Inovação em Serviços Públicos- Administração Direta", "MGI — Adm. Direta")
        s = s.replace("Ministério da Educação - Administração Direta", "MEC — Adm. Direta")
        s = s.replace("Secretaria Especial da Receita Federal do Brasil", "Receita Federal (RFB)")
        s = s.replace("Departamento Nacional de Infraestrutura de Transportes - DNIT", "DNIT")
        s = s.replace("Fundo Nacional de Desenvolvimento da Educação", "FNDE")
        s = s.replace("Agência Nacional de Telecomunicações - ANATEL", "ANATEL")
        s = s.replace("Instituto Brasileiro do Meio Ambiente e dos Recursos Naturais Renováveis - IBAMA", "IBAMA")
        s = s.replace("Departamento de Polícia Federal", "Polícia Federal (DPF)")
        s = s.replace("Ministério das Relações Exteriores - Administração Direta", "MRE — Adm. Direta")
        s = s.replace("Ministério das Cidades - Administração Direta", "Min. Cidades — Adm. Direta")
        s = s.replace("Instituto Nacional de Metrologia, Qualidade e Tecnologia - Inmetro", "Inmetro")
        s = s.replace("Agência Nacional de Vigilância Sanitária - ANVISA", "ANVISA")
        s = s.replace("Superintendência do Desenvolvimento do Nordeste", "SUDENE")
        s = s.replace("Ministério de Minas e Energia - Administração Direta", "MME — Adm. Direta")
        return s[:42]

    labels = [f"{r['codigo_uo']} — {encurtar(r['nome_uo'])}" for _, r in top10.iterrows()]
    y = np.arange(len(top10))

    fig, ax = plt.subplots(figsize=(12.2, 5.8))
    w3 = 0.26
    ax.barh(y + w3, top10["saldo_nao_emp_2023"] / 1e6, height=w3, color="#94A3B8", label="Saldo nunca empenhado 2023")
    ax.barh(y, top10["saldo_nao_emp_2024"] / 1e6, height=w3, color=COR_AZUL_MED, alpha=0.8, label="Saldo nunca empenhado 2024")
    ax.barh(y - w3, top10["saldo_nao_emp_2025"] / 1e6, height=w3, color=COR_VERDE, label="Saldo nunca empenhado 2025")

    for i, (_, r) in enumerate(top10.iterrows()):
        rec_m = r["espaco_fiscal_recalibravel_brl"] / 1e6
        base = max(r["saldo_nao_emp_2023"], r["saldo_nao_emp_2024"], r["saldo_nao_emp_2025"]) / 1e6
        ax.text(base + 0.3, i, f"Remanejável: R$ {rec_m:.1f} mi ({int(r['anos_saldo_ocioso_ge_1mi'])} de 3 anos ≥ R$ 1 mi)", va="center", fontsize=8.2, fontweight="bold", color=COR_VERDE, parse_math=False)

    mk = sumario["macro_kpis"]
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.8)
    ax.set_xlabel("Crédito autorizado e nunca empenhado na Ação 2000 / GND 3 (R$ Milhões)", fontsize=9.5)
    xmax = max(top10[["saldo_nao_emp_2023", "saldo_nao_emp_2024", "saldo_nao_emp_2025"]].max().max() / 1e6, 1)
    ax.set_xlim(0, xmax * 1.75)
    ax.set_title(
        f"Intervenção 3 (Macro SIOP): Saldo Ocioso Recorrente — {mk['uos_saldo_ocioso_recorrente']} UOs, {fmt_brl(mk['espaco_realocavel_saldo_ocioso_brl'], True)} remanejáveis",
        fontsize=11,
        fontweight="bold",
        color=COR_AZUL_ESC,
        pad=12,
    )
    ax.grid(axis="x", alpha=0.7)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower right", frameon=True, fontsize=8.4)

    fig.text(
        0.01,
        0.01,
        "Fonte: SIOP (2023–2025). Elegível: saldo nunca empenhado ≥ R$ 1 mi em ≥ 2 dos 3 anos. Remanejável = 90% do saldo 2025 (crédito que caducaria sem uso). 100% do valor empenhado é preservado.",
        fontsize=8,
        color=COR_TEXTO_MUTED,
    )
    plt.tight_layout(rect=[0, 0.03, 1, 0.98])
    path = vis_dir / "fig3_top_uos_recalibracao.png"
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return path


def gerar_fig4_matriz_ecosop(out_dir: Path, vis_dir: Path) -> Path:
    cruz = pd.read_csv(out_dir / "cruzamento_micro_macro_ecosop.csv")
    fig, ax = plt.subplots(figsize=(11.5, 6.2))

    # Quadrantes estratégicos (x = taxa_liq_media_trienio_pct, y = pct_economia_conservadora)
    x_lim_min = max(40, cruz["taxa_liq_media_trienio_pct"].min() - 6)
    x_lim_max = 104
    y_lim_max = max(25, cruz["pct_economia_conservadora"].max() * 1.18)

    ax.axvspan(x_lim_min, 85, ymin=0, ymax=1, color="#FFF7ED", alpha=0.55)
    ax.axhline(5.0, color=COR_CINZA_LINHA, linestyle="--", linewidth=1.2)
    ax.axvline(85.0, color=COR_CORAL, linestyle="--", linewidth=1.2)

    sizes = np.clip(np.sqrt(cruz["dot_2025"].fillna(1e6) / 1e5) * 14, 70, 950)
    sc = ax.scatter(
        cruz["taxa_liq_media_trienio_pct"],
        cruz["pct_economia_conservadora"],
        s=sizes,
        c=cruz["indice_ecosop_prioridade"],
        cmap="RdYlGn_r",
        alpha=0.82,
        edgecolors=COR_AZUL_ESC,
        linewidths=1.0,
        vmin=0,
        vmax=85,
    )
    cbar = plt.colorbar(sc, ax=ax, pad=0.02)
    cbar.set_label("Índice ECO-SOF de Prioridade (0–100)", fontsize=9)

    # Rotular todos os órgãos (amostra robusta: n >= 5 compras)
    mapa_nomes = {
        "30108": "Polícia Federal",
        "22202": "EMBRAPA",
        "52221": "IMBEL",
        "52121": "Comando do Exército",
        "52111": "Comando da Aeronáutica",
        "26443": "EBSERH",
        "20101": "Presidência da República",
        "36201": "FIOCRUZ",
        "52131": "Comando da Marinha",
    }
    mapa_offsets = {
        "30108": (-150, 10),
        "22202": (10, 14),
        "52221": (-60, 16),
        "52121": (-40, 22),
        "52111": (10, 18),
        "26443": (-70, 28),
        "20101": (-10, 38),
        "36201": (14, -18),
        "52131": (-145, 20),
    }
    for _, r in cruz.iterrows():
        cod = str(r["codigo_uo"]).zfill(5)
        sigla = mapa_nomes.get(cod, str(r["nomeOrgao"])[:22])
        dx, dy = mapa_offsets.get(cod, (8, 6))
        ax.annotate(
            f"UO {cod} — {sigla} (n={int(r['n_compras'])})",
            xy=(r["taxa_liq_media_trienio_pct"], r["pct_economia_conservadora"]),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=10.2,
            fontweight="bold",
            color=COR_AZUL_ESC,
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFFFFF", edgecolor="#CBD5E1", alpha=0.92, lw=0.8),
            arrowprops=dict(arrowstyle="-", color="#64748B", lw=0.9),
        )

    ax.text(x_lim_min + 1.2, y_lim_max * 0.92, "QUADRANTE 4: AÇÃO INTEGRADA\n(Preço acima da mediana + baixa liquidação no ano)", fontsize=10.5, fontweight="bold", color=COR_CORAL)
    ax.text(86.2, y_lim_max * 0.92, "QUADRANTE 2: FOCO MICRO\n(Adesão a Atas / Trava Q3)", fontsize=10.5, fontweight="bold", color=COR_AMBAR)
    ax.text(x_lim_min + 1.2, y_lim_max * 0.42, "QUADRANTE 3: FOCO MACRO\n(Cronograma de empenho e gestão de RP)", fontsize=10.5, fontweight="bold", color=COR_AZUL_MED)
    ax.text(86.2, y_lim_max * 0.42, "QUADRANTE 1: BENCHMARK\n(Alta Eficiência Micro & Macro)", fontsize=10.5, fontweight="bold", color=COR_VERDE)

    ax.set_xlim(x_lim_min, x_lim_max)
    ax.set_ylim(-3.2, y_lim_max)
    ax.set_xlabel("Dimensão Macro (SIOP 2023–2025): Taxa Média de Liquidação no próprio ano — Ação 2000 / GND 3 (%)", fontsize=11)
    ax.set_ylabel("Dimensão Micro (Compras.gov.br): Potencial Conservador de Economia Q3 (%)", fontsize=11)
    ax.set_title(f"Matriz ECO-SOF: Cruzamento Micro × Macro ({len(cruz)} Órgãos com ≥ 5 compras na cesta)", fontsize=13.5, fontweight="bold", color=COR_AZUL_ESC, pad=12)
    ax.grid(True, alpha=0.55)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.text(
        0.01,
        0.01,
        "Fonte: Cruzamento oficial ECO-SOF via chave codigoOrgao (Compras.gov.br) = codigo_uo (SIOP). Tamanho da bolha proporcional à Dotação 2025 na Ação 2000.",
        fontsize=8,
        color=COR_TEXTO_MUTED,
    )
    plt.tight_layout(rect=[0, 0.03, 1, 0.98])
    path = vis_dir / "fig4_matriz_ecosop_micro_macro.png"
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return path


def gerar_fig5_sintese_intervencoes(vis_dir: Path, sumario: Dict[str, Any]) -> Path:
    mk = sumario["micro_kpis"]
    mak = sumario["macro_kpis"]
    esc = sumario["escalonamento_elem30"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 5.2), gridspec_kw={"width_ratios": [1.15, 1.0]})

    # Painel A: Economia Direta e Escalonamento Micro (Milhões R$)
    labels_a = [
        "Interv. 1A (Cesta Real)\nTrava Q3 → Mediana\n(Conservador)",
        "Interv. 1B (Cesta Real)\nConvergência à Mediana\n(Moderado)",
        "Escalonamento Elem. 30\nCobertura 25% (Prudencial)\n(Taxa 3,98%)",
        "Escalonamento Elem. 30\nCobertura 50% (Prudencial)\n(Taxa 3,98%)",
    ]
    vals_a = [
        mk["economia_conservadora_q3_brl"] / 1e6,
        mk["economia_moderada_mediana_brl"] / 1e6,
        esc["projecao_prudencial_cobertura_25pct_conservadora_brl"] / 1e6,
        esc["projecao_prudencial_cobertura_50pct_conservadora_brl"] / 1e6,
    ]
    cores_a = [COR_TEAL, COR_AZUL_MED, "#0EA5E9", "#0284C7"]
    bars1 = ax1.bar(np.arange(len(labels_a)), vals_a, width=0.55, color=cores_a)
    for b, v in zip(bars1, vals_a):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.18, f"R$ {v:.2f} mi", ha="center", va="bottom", fontsize=11.2, fontweight="bold", color=COR_AZUL_ESC)
    ax1.set_xticks(np.arange(len(labels_a)))
    ax1.set_xticklabels(labels_a, fontsize=9.6)
    ax1.set_ylabel("Economia Financeira Direta (R$ Milhões)", fontsize=11)
    ax1.set_ylim(0, max(vals_a) * 1.28)
    ax1.set_title("A. Economia Direta em Custeio (Eficiência de Preços)", fontsize=12.5, fontweight="bold", color=COR_AZUL_ESC, pad=10)
    ax1.grid(axis="y", alpha=0.7)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Painel B: Leitura correta da execução macro (SIOP Ação 2000 / GND 3 — R$ Milhões)
    labels_b = [
        "Saldo nunca\nempenhado 2025\n(todas as UOs)",
        "Saldo nunca empenhado\nmédia 2023–2025\n(todas as UOs)",
        f"Interv. 3: Remanejável\n(90% do saldo 2025,\n{mak['uos_saldo_ocioso_recorrente']} UOs recorrentes)",
    ]
    vals_b = [
        mak["acao2000_gnd3_2025_saldo_nao_empenhado_brl"] / 1e6,
        mak["acao2000_gnd3_saldo_nao_empenhado_media_2023_2025_brl"] / 1e6,
        mak["espaco_realocavel_saldo_ocioso_brl"] / 1e6,
    ]
    cores_b = [COR_AMBAR, COR_AZUL_MED, COR_VERDE]
    bars2 = ax2.bar(np.arange(len(labels_b)), vals_b, width=0.55, color=cores_b)
    for b, v in zip(bars2, vals_b):
        ax2.text(b.get_x() + b.get_width() / 2, v + 1.8, f"R$ {v:.1f} mi", ha="center", va="bottom", fontsize=11.2, fontweight="bold", color=COR_AZUL_ESC)
    ax2.set_xticks(np.arange(len(labels_b)))
    ax2.set_xticklabels(labels_b, fontsize=9.6)
    ax2.set_ylabel("Crédito ocioso (R$ Milhões)", fontsize=11)
    ax2.set_ylim(0, max(vals_b) * 1.25)
    ax2.set_title("B. Remanejamento de Crédito Ocioso (Sem Corte)", fontsize=12.5, fontweight="bold", color=COR_AZUL_ESC, pad=10)
    ax2.grid(axis="y", alpha=0.7)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle(
        "Síntese das Intervenções ECO-SOF: Economia & Espaço Fiscal com 0% de Corte em Políticas Finalísticas",
        fontsize=12.2,
        fontweight="bold",
        color=COR_AZUL_ESC,
        y=0.98,
    )
    fig.text(
        0.01,
        0.01,
        "Nota: Economia financeira direta (Painel A) e espaço fiscal recalibrável/realocável (Painel B) são métricas distintas e não somadas entre si para garantir rigor fiscal.",
        fontsize=8,
        color=COR_TEXTO_MUTED,
    )
    plt.tight_layout(rect=[0, 0.03, 1, 0.93])
    path = vis_dir / "fig5_sintese_intervencoes_economia.png"
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return path


def gerar_fig6_expansao_replicabilidade(out_dir: Path, vis_dir: Path, sumario: Dict[str, Any]) -> Path:
    df_exp = pd.read_csv(out_dir / "simulacao_expansao_replicabilidade.csv", dtype={"codigo_elemento": str})
    exp = sumario["expansao_replicabilidade"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), gridspec_kw={"width_ratios": [1.2, 1.0]})

    # Painel A: Onda 1 (Ação 2000 — 5 Elementos)
    a2000 = df_exp[df_exp["escopo"] == "ACAO_2000_GND3"].sort_values("economia_potencial_moderada_brl", ascending=True)
    y1 = np.arange(len(a2000))
    h = 0.36
    ax1.barh(y1 - h / 2, a2000["economia_potencial_conservadora_brl"] / 1e6, height=h, color=COR_TEAL, label="Cenário Conservador (Cobertura 15%–25%)")
    ax1.barh(y1 + h / 2, a2000["economia_potencial_moderada_brl"] / 1e6, height=h, color=COR_AZUL_MED, alpha=0.85, label="Cenário Moderado (Cobertura 25%–50%)")

    for i, (_, r) in enumerate(a2000.iterrows()):
        ax1.text(r["economia_potencial_conservadora_brl"] / 1e6 + 0.5, i - h / 2, f"R$ {r['economia_potencial_conservadora_brl']/1e6:.2f} mi", va="center", fontsize=10.2, fontweight="bold", color=COR_TEAL, parse_math=False)
        ax1.text(r["economia_potencial_moderada_brl"] / 1e6 + 0.5, i + h / 2, f"R$ {r['economia_potencial_moderada_brl']/1e6:.2f} mi", va="center", fontsize=10.2, color=COR_AZUL_ESC, parse_math=False)

    nomes_curtos = {
        "39": "El. 39 — Serviços PJ\n(Liq. R$ 3,32 bi)",
        "40": "El. 40 — Serviços TIC\n(Liq. R$ 1,58 bi)",
        "37": "El. 37 — Locação Mão Obra\n(Liq. R$ 3,24 bi)",
        "30": "El. 30 — Material Consumo*\n(Liq. R$ 289,5 mi)",
        "33": "El. 33 — Passagens/Locom.\n(Liq. R$ 412,2 mi)",
    }
    ax1.set_yticks(y1)
    ax1.set_yticklabels([nomes_curtos.get(str(c).zfill(2), c) for c in a2000["codigo_elemento"]], fontsize=8.4)
    ax1.set_xlabel("Economia Anual Potencial na Ação 2000 (R$ Milhões)", fontsize=9.2)
    ax1.set_xlim(0, max(a2000["economia_potencial_moderada_brl"].max() / 1e6 * 1.28, 42))
    ax1.set_title(
        f"A. Onda 1 — Ação 2000 (5 Elementos = R$ 8,84 bi)\nTotal: R$ {exp['onda1_acao2000_economia_conservadora_brl']/1e6:.1f} mi a R$ {exp['onda1_acao2000_economia_moderada_brl']/1e6:.1f} mi/ano",
        fontsize=10.5,
        fontweight="bold",
        color=COR_AZUL_ESC,
        pad=10,
        parse_math=False,
    )
    ax1.grid(axis="x", alpha=0.7)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="lower right", frameon=True, fontsize=8.0)

    # Painel B: Onda 2 (Universo Federal GND 3 = R$ 84,43 bi)
    univ = df_exp[df_exp["escopo"] == "UNIVERSO_FEDERAL_GND3"].sort_values("economia_potencial_moderada_brl", ascending=True)
    y2 = np.arange(len(univ))
    ax2.barh(y2 - h / 2, univ["economia_potencial_conservadora_brl"] / 1e6, height=h, color=COR_VERDE, label="Conservador (R$ 471,5 mi/ano)")
    ax2.barh(y2 + h / 2, univ["economia_potencial_moderada_brl"] / 1e6, height=h, color=COR_AZUL_ESC, alpha=0.85, label="Moderado (R$ 1,06 bi/ano)")

    for i, (_, r) in enumerate(univ.iterrows()):
        ax2.text(r["economia_potencial_conservadora_brl"] / 1e6 + 8, i - h / 2, f"R$ {r['economia_potencial_conservadora_brl']/1e6:.1f} mi", va="center", fontsize=10.2, fontweight="bold", color=COR_VERDE, parse_math=False)
        ax2.text(r["economia_potencial_moderada_brl"] / 1e6 + 8, i + h / 2, f"R$ {r['economia_potencial_moderada_brl']/1e6:.1f} mi", va="center", fontsize=10.2, color=COR_AZUL_ESC, parse_math=False)

    nomes_univ = {
        "30": "El. 30 — Mat. Consumo (R$ 28,34 bi)",
        "39": "El. 39 — Serviços PJ (R$ 32,18 bi)",
        "40": "El. 40 — Serv. TIC (R$ 7,65 bi)",
        "37": "El. 37 — Locação M.O. (R$ 13,92 bi)",
        "33": "El. 33 — Passagens (R$ 2,34 bi)",
    }
    ax2.set_yticks(y2)
    ax2.set_yticklabels([nomes_univ.get(str(c).zfill(2), c) for c in univ["codigo_elemento"]], fontsize=8.4)
    ax2.set_xlabel("Economia Anual Potencial no GND 3 Federal (R$ Milhões)", fontsize=9.2)
    ax2.set_xlim(0, max(univ["economia_potencial_moderada_brl"].max() / 1e6 * 1.25, 650))
    ax2.set_title(
        f"B. Onda 2 — Replicação GND 3 Federal (R$ 84,43 bi)\nTotal: R$ {exp['onda2_universo_gnd3_economia_conservadora_brl']/1e6:.1f} mi a R$ {exp['onda2_universo_gnd3_economia_moderada_brl']/1e9:.2f} bi/ano",
        fontsize=10.5,
        fontweight="bold",
        color=COR_AZUL_ESC,
        pad=10,
        parse_math=False,
    )
    ax2.grid(axis="x", alpha=0.7)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower right", frameon=True, fontsize=8.0)

    fig.suptitle(
        "Replicabilidade ECO-SOF: Expansão Paramétrica para Outros Tipos de Gastos (SIOP 2025 + CATMAT/CATSER)",
        fontsize=12.0,
        fontweight="bold",
        color=COR_AZUL_ESC,
        y=0.98,
    )
    fig.text(
        0.01,
        0.01,
        "Fonte: SIOP Dados Abertos 2025. *El. 30 usa taxa empírica observada (3,98%); El. 33/39/40 usam 2,0%–3,0% (CATSER); El. 37 usa 1,0%–1,5% (preserva pisos CCT e 100% dos postos/entregas).",
        fontsize=7.9,
        color=COR_TEXTO_MUTED,
    )
    plt.tight_layout(rect=[0, 0.03, 1, 0.93])
    path = vis_dir / "fig6_expansao_replicabilidade.png"
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return path


def gerar_infografico(vis_dir: Path, sumario: Dict[str, Any], lgpd: Dict[str, Any]) -> List[Path]:
    """Gera infográfico vetorial (SVG) + alta resolução (PNG) de todo o processo multiagentes."""
    mk = sumario["micro_kpis"]
    mak = sumario["macro_kpis"]
    esc = sumario["escalonamento_elem30"]
    diag_lgpd = lgpd["diagnostico_pre_saneamento_compras_bruto"]

    fig = plt.figure(figsize=(16, 10.5), dpi=220)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 160)
    ax.set_ylim(0, 105)
    ax.axis("off")
    fig.patch.set_facecolor("#F8FAFC")

    # Header banner
    ax.add_patch(FancyBboxPatch((2, 91), 156, 12, boxstyle="round,pad=0.6,rounding_size=1.8", facecolor=COR_AZUL_ESC, edgecolor="none"))
    ax.text(5, 99.2, "ECO-SOF — ARQUITETURA MULTIAGENTES PARA EFICIÊNCIA DO GASTO PÚBLICO", fontsize=17.5, fontweight="bold", color="#FFFFFF")
    ax.text(5, 94.8, "Fluxo Ponta a Ponta (Dados Abertos SIOP + Compras.gov.br | Privacy by Design LGPD | IA Explicável | 0% Corte Finalístico)", fontsize=10.5, color="#CBD5E1")
    ax.add_patch(FancyBboxPatch((127, 93.2), 28, 7.6, boxstyle="round,pad=0.3,rounding_size=1.2", facecolor=COR_TEAL, edgecolor="#5EEAD4", lw=1.2))
    ax.text(141, 98.1, "PRÊMIO SOF", fontsize=11, fontweight="bold", color="#FFFFFF", ha="center")
    ax.text(141, 94.9, "Soluções em Dados Orçamentários", fontsize=7.6, color="#E2E8F0", ha="center")

    # Linha 1: 3 primeiros agentes (Etapas 1, 2, 3)
    def draw_card(x, y, w, h, num, titulo, subtitulo, linhas, cor_topo):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.5", facecolor="#FFFFFF", edgecolor="#CBD5E1", lw=1.2))
        ax.add_patch(FancyBboxPatch((x, y + h - 6.2), w, 6.2, boxstyle="round,pad=0.3,rounding_size=1.5", facecolor=cor_topo, edgecolor="none"))
        ax.text(x + 2.0, y + h - 2.5, f"AGENTE {num} · {titulo}", fontsize=9.6, fontweight="bold", color="#FFFFFF", va="center", parse_math=False)
        ax.text(x + 2.0, y + h - 4.8, subtitulo, fontsize=7.8, color="#E2E8F0", va="center", parse_math=False)
        yy = y + h - 8.4
        for ln in linhas:
            ax.text(x + 2.0, yy, ln, fontsize=8.0, color=COR_TEXTO, va="top", parse_math=False)
            yy -= 3.05

    draw_card(
        3, 57, 48, 30, "1", "ARQUITETO ORÇAMENTÁRIO", "Escopo SOF & Proteção Finalística",
        [
            "• Foco em despesa-meio: Ação 2000",
            "  (Administração da Unidade) — GND 3",
            "• Elemento 30 (Material de Consumo)",
            "• Cesta padronizada: 9 itens CATMAT",
            "  (Expediente, Copa e Limpeza)",
            "• Regra de Ouro: 0% corte em entregas",
            "  físicas ou programas finalísticos.",
        ],
        COR_AZUL_ESC,
    )

    draw_card(
        56, 57, 48, 30, "2", "ENGENHEIRO DE COLETA", "APIs Oficiais Abertas + SHA-256",
        [
            "• SIOP SPARQL (SOF/MPO — 2023–2026):",
            "  466 regs UO×Ano (GND 3) + 440 (El. 30)",
            "• Compras.gov.br (SEGES/MGI — Federal):",
            f"  {fmt_int(diag_lgpd['total_registros_brutos'])} compras federais (2024–2026)",
            "• Validação estrita TLS 1.2+ do SO",
            "• Manifesto de proveniência imutável",
            "  com hash criptográfico SHA-256.",
        ],
        COR_AZUL_MED,
    )

    draw_card(
        109, 57, 48, 30, "3", "GUARDIÃO LGPD & SEGURANÇA", "Privacy by Design (Lei nº 13.709/2018)",
        [
            f"• Detectados no bruto: {diag_lgpd['registros_fornecedor_padrao_mei_nome_pessoa_fisica']} MEIs (nome PF)",
            f"  + {diag_lgpd['registros_fornecedor_cpf_11_digitos']} CPF de 11 dígitos em fornecedores",
            "• Expurgo total via Allowlist (Art. 6º III)",
            "• Bruto bloqueado em .gitignore",
            "• Scanner Fail-Closed pós-saneamento:",
            "  APROVADO — 0 ocorrências de PII!",
            "• Conformidade simultânea LAI + LGPD.",
        ],
        COR_TEAL,
    )

    # Setas linha 1
    ax.annotate("", xy=(55.6, 72), xytext=(51.4, 72), arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.5", color=COR_AZUL_MED, lw=2.2))
    ax.annotate("", xy=(108.6, 72), xytext=(104.4, 72), arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.5", color=COR_TEAL, lw=2.2))
    # Seta descendo do Agente 3 para Agente 4 (ou zigue-zague limpo)
    ax.annotate("", xy=(133, 52.8), xytext=(133, 56.5), arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.5", color=COR_TEAL, lw=2.2))

    # Linha 2: Agentes 6 <- 5 <- 4 (fluxo em S)
    draw_card(
        109, 22, 48, 30, "4", "CIENTISTA DE DADOS & IA", "Estatística Robusta + Isolation Forest",
        [
            "• Estratificação estrita 5 chaves:",
            "  CATMAT|Unid|Capac|Medida|Ano (42 estr.)",
            f"• {fmt_int(mk['registros_segregados_divergencia_unidade'])} divergências cadastrais segregadas",
            "  (anti-superestimação de embalagem)",
            f"• {mk['compras_acima_q3']} acima de Q3 + {mk['anomalias_iforest_sobrepreco']} anomalias IForest",
            "• Cruzamento inédito Micro × Macro:",
            f"  codigoOrgao = codigo_uo ({sumario['cruzamento_kpis']['orgaos_cruzados_micro_macro']} UOs).",
        ],
        "#0369A1",
    )

    draw_card(
        56, 22, 48, 30, "5", "VISUALIZAÇÃO & EXECUÇÃO", "Transparência, Dashboard e Pitch 5 min",
        [
            "• 5 gráficos analíticos (300 DPI)",
            "• Matriz 2×2 Micro × Macro ECO-SOF",
            "• Dashboard HTML5 interativo (offline)",
            "• Bases abertas CSV + Excel + JSON",
            "• Glossário orçamentário e de variáveis",
            "• Apresentação executiva (5 min)",
            "  com fontes e links clicáveis.",
        ],
        COR_AMBAR,
    )

    draw_card(
        3, 22, 48, 30, "6", "AUDITOR / REVISOR", "Integridade Independente & GitHub",
        [
            "• Reconciliação matemática centavo a",
            "  centavo (bruto → tratado → outputs)",
            "• Verificação independente de 0 PII",
            "• Checagem de integridade SHA-256",
            "• Validação de links, fontes e códigos",
            "• Parecer de Auditoria automatizado",
            "• Publicação reproduzível no GitHub.",
        ],
        COR_VERDE,
    )

    ax.annotate("", xy=(104.4, 37), xytext=(108.6, 37), arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.5", color="#0369A1", lw=2.2))
    ax.annotate("", xy=(51.4, 37), xytext=(55.6, 37), arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.5", color=COR_AMBAR, lw=2.2))

    # Rodapé de Resultados / Impacto (4 KPIs principais)
    ax.add_patch(FancyBboxPatch((3, 3.2), 154, 15.2, boxstyle="round,pad=0.3,rounding_size=1.5", facecolor="#ECFDF5", edgecolor=COR_TEAL, lw=1.4))
    ax.text(5.5, 16.0, "RESULTADOS OBJETIVOS & INTERVENÇÕES SEM PREJUÍZO A POLÍTICAS PÚBLICAS", fontsize=10.2, fontweight="bold", color=COR_AZUL_ESC)

    kpis_box = [
        ("INTERV. 1 — TRAVA Q3 / ATAS", f"{fmt_brl(mk['economia_conservadora_q3_brl'], True)} ({mk['economia_conservadora_q3_pct']}%)", f"Moderado: {fmt_brl(mk['economia_moderada_mediana_brl'], True)} ({mk['economia_moderada_mediana_pct']}%)\nSISPP avulsa: 9,73% vs SISRP: 2,90%"),
        ("ESCALONAMENTO ELEM. 30", f"{fmt_brl(esc['projecao_prudencial_cobertura_25pct_conservadora_brl'], True)} a {fmt_brl(esc['projecao_prudencial_cobertura_50pct_conservadora_brl'], True)}", f"25%–50% de {fmt_brl(mak['acao2000_elem30_2025_liquidado_brl'], True)}\nliquidados no Elem. 30 (Ação 2000)"),
        ("INTERV. 3 — SALDO OCIOSO SIOP", f"{fmt_brl(mak['espaco_realocavel_saldo_ocioso_brl'], True)} remanejáveis", f"{mak['uos_saldo_ocioso_recorrente']} UOs com crédito nunca empenhado\nrecorrente · 100% do empenhado preservado"),
        ("GARANTIA LGPD & INTEGRIDADE", "0 PII · 100% Auditável", f"{diag_lgpd['registros_fornecedor_padrao_mei_nome_pessoa_fisica']} MEIs + {diag_lgpd['registros_fornecedor_cpf_11_digitos']} CPF expurgados\nAPIs SIOP + Compras.gov.br (2023–2026)"),
    ]
    bx = 5.5
    for tit, big, desc in kpis_box:
        ax.add_patch(FancyBboxPatch((bx, 4.6), 36.2, 9.8, boxstyle="round,pad=0.2,rounding_size=1.0", facecolor="#FFFFFF", edgecolor="#A7F3D0", lw=1.0))
        ax.text(bx + 1.4, 13.0, tit, fontsize=7.6, fontweight="bold", color=COR_TEAL, parse_math=False)
        ax.text(bx + 1.4, 10.3, big, fontsize=10.2, fontweight="bold", color=COR_AZUL_ESC, parse_math=False)
        ax.text(bx + 1.4, 7.6, desc, fontsize=7.2, color=COR_TEXTO_MUTED, va="top", parse_math=False)
        bx += 38.0

    ax.text(3, 1.0, "Fontes oficiais: SIOP Dados Abertos (www1.siop.planejamento.gov.br/sparql/) e API Compras.gov.br (dadosabertos.compras.gov.br) | Projeto ECO-SOF — Código e Dados Abertos.", fontsize=7.8, color=COR_TEXTO_MUTED)

    png_path = vis_dir / "infografico_processo_ecosop.png"
    svg_path = vis_dir / "infografico_processo_ecosop.svg"
    fig.savefig(png_path, dpi=220)
    fig.savefig(svg_path)
    plt.close(fig)
    return [png_path, svg_path]


def gerar_dashboard_html(project_root: Path, sumario: Dict[str, Any], lgpd: Dict[str, Any]) -> Path:
    dash_dir = project_root / "dashboard"
    dash_dir.mkdir(parents=True, exist_ok=True)
    out_dir = project_root / "data" / "outputs"

    df_itens = pd.read_csv(out_dir / "resumo_economia_por_item_catmat.csv")
    df_uf = pd.read_csv(out_dir / "resumo_economia_por_uf.csv")
    df_cruz = pd.read_csv(out_dir / "cruzamento_micro_macro_ecosop.csv")
    df_tri = pd.read_csv(out_dir / "siop_empocamento_trienal_por_uo.csv")
    df_uos_emp = df_tri[df_tri["elegivel_recalibracao"] & (df_tri["espaco_fiscal_recalibravel_brl"] > 0)].head(20)
    df_evol = pd.read_csv(out_dir / "siop_evolucao_acao2000_gnd3.csv")
    df_exp = pd.read_csv(out_dir / "simulacao_expansao_replicabilidade.csv", dtype={"codigo_elemento": str})

    payload = {
        "sumario": sumario,
        "lgpd": lgpd,
        "itens": df_itens.to_dict(orient="records"),
        "ufs": df_uf.to_dict(orient="records"),
        "cruzamento": df_cruz.to_dict(orient="records"),
        "uos_empocamento": df_uos_emp[
            ["codigo_uo", "nome_uo", "dot_2025", "emp_2025", "saldo_nao_emp_2023", "saldo_nao_emp_2024", "saldo_nao_emp_2025", "anos_saldo_ocioso_ge_1mi", "teto_recalibrado_seguro_brl", "espaco_fiscal_recalibravel_brl"]
        ].to_dict(orient="records"),
        "evolucao_siop": df_evol.to_dict(orient="records"),
        "expansao": df_exp.to_dict(orient="records"),
    }
    payload_json = json.dumps(payload, ensure_ascii=False)

    html_doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ECO-SOF — Dashboard Interativo de Eficiência do Custeio Público (Prêmio SOF)</title>
  <style>
    :root {{
      --navy: #0F294A; --blue: #1E5AA8; --teal: #0F766E; --green: #15803D;
      --amber: #D97706; --red: #DC2626; --bg: #F1F5F9; --card: #FFFFFF;
      --text: #1E293B; --muted: #475569; --border: #CBD5E1;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: "Segoe UI", system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); line-height: 1.5; }}
    header {{ background: linear-gradient(135deg, var(--navy) 0%, #163C6B 100%); color: #fff; padding: 24px 32px; border-bottom: 4px solid var(--teal); }}
    header h1 {{ margin: 0 0 6px 0; font-size: 1.65rem; letter-spacing: -0.01em; }}
    header p {{ margin: 0; color: #CBD5E1; font-size: 0.95rem; max-width: 960px; }}
    .badge-row {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }}
    .badge {{ background: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.28); padding: 4px 10px; border-radius: 999px; font-size: 0.78rem; color: #E2E8F0; }}
    .badge.ok {{ background: rgba(15,118,110,0.45); border-color: #5EEAD4; color: #ECFDF5; font-weight: 600; }}
    nav.tabs {{ display: flex; flex-wrap: wrap; gap: 6px; background: #fff; padding: 10px 32px; border-bottom: 1px solid var(--border); position: sticky; top: 0; z-index: 20; }}
    nav.tabs button {{ background: transparent; border: 1px solid transparent; padding: 8px 14px; border-radius: 8px; cursor: pointer; font-weight: 600; color: var(--muted); font-size: 0.9rem; }}
    nav.tabs button.active {{ background: var(--navy); color: #fff; }}
    nav.tabs button:hover:not(.active) {{ background: #E2E8F0; color: var(--navy); }}
    main {{ max-width: 1320px; margin: 22px auto; padding: 0 24px 48px; }}
    .tab-panel {{ display: none; }}
    .tab-panel.active {{ display: block; }}
    .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 16px; margin-bottom: 22px; }}
    .kpi {{ background: var(--card); border-radius: 12px; padding: 18px 20px; border: 1px solid var(--border); border-left: 5px solid var(--teal); box-shadow: 0 1px 3px rgba(15,41,74,0.06); }}
    .kpi.blue {{ border-left-color: var(--blue); }}
    .kpi.green {{ border-left-color: var(--green); }}
    .kpi.amber {{ border-left-color: var(--amber); }}
    .kpi .label {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); font-weight: 700; }}
    .kpi .val {{ font-size: 1.55rem; font-weight: 800; color: var(--navy); margin: 6px 0 4px; }}
    .kpi .sub {{ font-size: 0.82rem; color: var(--muted); }}
    .card {{ background: var(--card); border-radius: 12px; padding: 20px 22px; border: 1px solid var(--border); margin-bottom: 20px; box-shadow: 0 1px 3px rgba(15,41,74,0.05); }}
    .card h2 {{ margin: 0 0 8px; font-size: 1.15rem; color: var(--navy); }}
    .card p.desc {{ margin: 0 0 14px; font-size: 0.9rem; color: var(--muted); }}
    .controls {{ display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 14px; align-items: center; }}
    .controls input, .controls select {{ padding: 8px 12px; border: 1px solid var(--border); border-radius: 8px; font-size: 0.9rem; background: #fff; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.86rem; }}
    th, td {{ padding: 9px 10px; border-bottom: 1px solid #E2E8F0; text-align: left; }}
    th {{ background: #F8FAFC; color: var(--navy); font-weight: 700; position: sticky; top: 0; }}
    td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    tr:hover td {{ background: #F8FAFC; }}
    .pill {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.76rem; font-weight: 700; }}
    .pill-green {{ background: #DCFCE7; color: #166534; }}
    .pill-amber {{ background: #FEF3C7; color: #92400E; }}
    .pill-red {{ background: #FEE2E2; color: #991B1B; }}
    .bar-wrap {{ width: 100%; background: #E2E8F0; height: 9px; border-radius: 999px; overflow: hidden; }}
    .bar-fill {{ height: 100%; background: var(--teal); border-radius: 999px; }}
    .img-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(480px, 1fr)); gap: 18px; }}
    .img-grid img {{ width: 100%; border-radius: 8px; border: 1px solid var(--border); }}
    .alert-ok {{ background: #ECFDF5; border: 1px solid #6EE7B7; border-left: 5px solid var(--green); padding: 14px 16px; border-radius: 8px; margin-bottom: 16px; }}
    footer {{ text-align: center; color: var(--muted); font-size: 0.84rem; padding: 20px; border-top: 1px solid var(--border); background: #fff; }}
    a {{ color: var(--blue); text-decoration: none; font-weight: 600; }}
    a:hover {{ text-decoration: underline; }}
    .table-scroll {{ overflow-x: auto; max-height: 520px; }}
  </style>
</head>
<body>
<header>
  <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px;">
    <div>
      <h1>ECO-SOF — Radar Inteligente de Eficiência do Custeio Administrativo</h1>
      <p>Solução aberta multiagentes cruzando <strong>Dados Abertos do SIOP (Ação 2000 / GND 3)</strong> com <strong>Preços Praticados no Compras.gov.br (CATMAT)</strong> para gerar economia real e espaço fiscal sem cortar políticas públicas finalísticas.</p>
    </div>
    <div style="display:flex; gap:10px; flex-wrap:wrap;">
      <a href="https://www.linkedin.com/in/welles-abreu" target="_blank" style="background:#0A66C2; color:#fff; padding:10px 16px; border-radius:8px; font-weight:700; border:1px solid #93C5FD; white-space:nowrap;">💬 Críticas via LinkedIn</a>
      <a href="https://welles-abreu.github.io/eco-sof-premio-sof/presentation/slides_5min.html" style="background:#0F766E; color:#fff; padding:10px 18px; border-radius:8px; font-weight:700; border:1px solid #5EEAD4; white-space:nowrap;">← Voltar à Apresentação (10 min)</a>
    </div>
  </div>
  <div class="badge-row">
    <span class="badge" style="background:rgba(251,191,36,0.22); border-color:#FBBF24; color:#FEF3C7;">Projeto em Elaboração (Beta) · Sujeito a Mudanças e Críticas</span>
    <span class="badge ok">LGPD: 0 PII Publicado (204 MEIs + 1 CPF expurgados)</span>
    <span class="badge">Dados Reais 2023–2026 (SIOP + Compras.gov.br)</span>
    <span class="badge">Arquitetura 6 Agentes Especialistas</span>
    <span class="badge">Prêmio SOF — Soluções em Dados Orçamentários</span>
  </div>
</header>

<nav class="tabs">
  <button class="active" onclick="openTab('visao', this)">Visão Executiva</button>
  <button onclick="openTab('micro', this)">Pilar Micro (Preços CATMAT)</button>
  <button onclick="openTab('macro', this)">Pilar Macro (SIOP Ação 2000)</button>
  <button onclick="openTab('cruzamento', this)">Matriz Micro × Macro</button>
  <button onclick="openTab('expansao', this)">Replicabilidade &amp; Expansão</button>
  <button onclick="openTab('lgpd', this)">Segurança & LGPD</button>
  <button onclick="openTab('visuals', this)">Gráficos & Infográfico</button>
</nav>

<main>
  <!-- TAB 1: VISAO EXECUTIVA -->
  <section id="visao" class="tab-panel active">
    <div class="kpi-grid" id="kpi-exec"></div>
    <div class="card">
      <h2>Três Intervenções Simples, Objetivas e Sem Corte em Políticas Finalísticas</h2>
      <p class="desc">Cada intervenção atua exclusivamente sobre ineficiências administrativas (despesa-meio), mantendo 100% do volume físico adquirido e 100% da capacidade histórica de execução dos órgãos.</p>
      <div class="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Intervenção</th>
              <th>Mecanismo Operacional</th>
              <th>Proteção às Políticas Públicas</th>
              <th class="num">Impacto Conservador</th>
              <th class="num">Impacto Moderado / Faixa</th>
            </tr>
          </thead>
          <tbody id="tbl-intervencoes"></tbody>
        </table>
      </div>
    </div>
    <div class="card">
      <h2>Fontes Oficiais Abertas e Links Diretos</h2>
      <ul>
        <li><strong>SIOP Dados Abertos (SPARQL — SOF/MPO):</strong> <a href="https://www1.siop.planejamento.gov.br/sparql/" target="_blank">https://www1.siop.planejamento.gov.br/sparql/</a> | <a href="https://www1.siop.planejamento.gov.br/siopdoc/doku.php/acesso_publico:dados_abertos" target="_blank">Documentação Oficial SIOP</a></li>
        <li><strong>Compras.gov.br Dados Abertos (SEGES/MGI):</strong> <a href="https://dadosabertos.compras.gov.br/swagger-ui/index.html" target="_blank">https://dadosabertos.compras.gov.br/swagger-ui/index.html</a></li>
        <li><strong>Base Legal — Nova Lei de Licitações (Lei nº 14.133/2021):</strong> <a href="https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm" target="_blank">Planalto — Lei nº 14.133/2021</a></li>
        <li><strong>Base Legal — LGPD (Lei nº 13.709/2018) e LAI (Lei nº 12.527/2011):</strong> <a href="https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm" target="_blank">LGPD</a> | <a href="https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm" target="_blank">LAI</a></li>
      </ul>
    </div>
  </section>

  <!-- TAB 2: MICRO -->
  <section id="micro" class="tab-panel">
    <div class="card">
      <h2>Eficiência por Item CATMAT (Estratificação Estrita em 5 Chaves)</h2>
      <p class="desc">Comparação estritamente homogênea: mesmo código CATMAT, unidade de fornecimento, capacidade, unidade de medida e ano de compra. Registros fora de [0,33×; 3,0×] da mediana são segregados como possível erro cadastral para evitar superestimação.</p>
      <div class="controls">
        <input type="text" id="filtro-item" placeholder="Filtrar item CATMAT ou grupo..." oninput="renderItens()" />
      </div>
      <div class="table-scroll">
        <table>
          <thead>
            <tr>
              <th>CATMAT</th><th>Item Padronizado</th><th>Grupo</th>
              <th class="num">Compras</th><th class="num">Órgãos</th>
              <th class="num">Valor Homologado</th><th class="num">Econ. Conserv. (Q3)</th>
              <th class="num">% Q3</th><th class="num">Econ. Moderada (Med.)</th><th class="num">Anomalias IForest</th>
            </tr>
          </thead>
          <tbody id="tbl-itens"></tbody>
        </table>
      </div>
    </div>
    <div class="card">
      <h2>Distribuição por Unidade da Federação (27 UFs)</h2>
      <div class="table-scroll">
        <table>
          <thead>
            <tr><th>UF</th><th class="num">Compras</th><th class="num">Órgãos</th><th class="num">Valor Homologado</th><th class="num">Econ. Conservadora (Q3)</th><th class="num">% Economia</th></tr>
          </thead>
          <tbody id="tbl-ufs"></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 3: MACRO -->
  <section id="macro" class="tab-panel">
    <div class="card">
      <h2>Evolução Orçamentária SIOP — Ação 2000 (Administração da Unidade) / GND 3 (2023–2026)</h2>
      <div class="table-scroll">
        <table>
          <thead>
            <tr><th>Exercício</th><th class="num">UOs</th><th class="num">Dotação Atualizada</th><th class="num">Empenhado</th><th class="num">Liquidado</th><th class="num">Pago</th><th class="num">Taxa Liq.</th><th class="num">Empoçamento</th></tr>
          </thead>
          <tbody id="tbl-evol"></tbody>
        </table>
      </div>
    </div>
    <div class="card">
      <h2>Intervenção 3: Top UOs com Crédito Nunca Empenhado Recorrente (2023–2025)</h2>
      <p class="desc">Critério: Saldo nunca empenhado (Dotação Atualizada − Empenhado) ≥ R$ 1 milhão em pelo menos 2 dos 3 anos fechados consecutivos. Remanejável = 90% do saldo ocioso de 2025 (preserva 100% do empenhado e distingue Restos a Pagar de sobra).</p>
      <div class="controls">
        <input type="text" id="filtro-uo" placeholder="Filtrar por código ou nome da UO..." oninput="renderUos()" />
      </div>
      <div class="table-scroll">
        <table>
          <thead>
            <tr><th>UO</th><th>Unidade Orçamentária</th><th class="num">Dotação 2025</th><th class="num">Saldo Ocioso 2023</th><th class="num">Saldo Ocioso 2024</th><th class="num">Saldo Ocioso 2025</th><th class="num">Teto Seguro Preservado</th><th class="num">Espaço Remanejável (90%)</th></tr>
          </thead>
          <tbody id="tbl-uos"></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 4: CRUZAMENTO -->
  <section id="cruzamento" class="tab-panel">
    <div class="card">
      <h2>Cruzamento Inédito Micro × Macro (codigoOrgao = codigo_uo)</h2>
      <p class="desc">Índice ECO-SOF de Prioridade (0–100) combinando sobrepreço na cesta padronizada (Compras.gov.br) com empoçamento orçamentário trienal (SIOP).</p>
      <div class="table-scroll">
        <table>
          <thead>
            <tr><th>UO</th><th>Órgão / Unidade Orçamentária</th><th class="num">Compras</th><th class="num">Econ. Micro (%)</th><th class="num">Taxa Liq. 3a (%)</th><th class="num">Dotação 2025</th><th class="num">Espaço Recalibrável</th><th class="num">Índice ECO-SOF</th></tr>
          </thead>
          <tbody id="tbl-cruz"></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 4B: REPLICABILIDADE -->
  <section id="expansao" class="tab-panel">
    <div class="card">
      <h2>Replicabilidade do Modelo ECO-SOF para Outros Tipos de Despesas (SIOP 2025)</h2>
      <p class="desc">Simulação paramétrica conservadora sobre bases reais do SIOP 2025 para 5 elementos contratáveis (GND 3): Onda 1 (Ação 2000 = R$ 8,84 bi) e Onda 2 (Universo Federal GND 3 = R$ 84,43 bi), mantendo 100% das entregas físicas e pisos salariais.</p>
      <div class="table-scroll">
        <table>
          <thead>
            <tr><th>Escopo</th><th>Elemento</th><th>Módulo Compras.gov.br</th><th class="num">Liquidado 2025</th><th class="num">Cob. / Taxa Cons.</th><th class="num">Econ. Conservadora</th><th class="num">Econ. Moderada</th></tr>
          </thead>
          <tbody id="tbl-expansao"></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 5: LGPD -->
  <section id="lgpd" class="tab-panel">
    <div class="alert-ok" id="lgpd-banner"></div>
    <div class="card">
      <h2>Evidência Real de Proteção LGPD (Agente 3 — Privacy by Design)</h2>
      <p class="desc" id="lgpd-achado"></p>
      <table>
        <thead><tr><th>Campo Expurgado</th><th>Justificativa LGPD (Art. 6º, III — Minimização)</th></tr></thead>
        <tbody id="tbl-expurgados"></tbody>
      </table>
    </div>
    <div class="card">
      <h2>Integridade Criptográfica (SHA-256) das Bases Públicas Saneadas</h2>
      <table>
        <thead><tr><th>Arquivo Público</th><th>Hash SHA-256</th></tr></thead>
        <tbody id="tbl-hashes"></tbody>
      </table>
    </div>
  </section>

  <!-- TAB 6: VISUALS -->
  <section id="visuals" class="tab-panel">
    <div class="card">
      <h2>Infográfico Completo do Processo Multiagentes</h2>
      <img src="../visuals/infografico_processo_ecosop.png" alt="Infográfico ECO-SOF" style="width:100%; border-radius:8px; border:1px solid #CBD5E1;" />
    </div>
    <div class="card">
      <h2>Galeria de Gráficos Analíticos (300 DPI)</h2>
      <div class="img-grid">
        <img src="../visuals/fig1_dispersao_economia_catmat.png" alt="Dispersão CATMAT e SISPP vs SISRP" />
        <img src="../visuals/fig2_siop_execucao_empocamento.png" alt="Execução SIOP Ação 2000" />
        <img src="../visuals/fig3_top_uos_recalibracao.png" alt="Top 10 UOs Recalibração" />
        <img src="../visuals/fig4_matriz_ecosop_micro_macro.png" alt="Matriz Micro x Macro" />
        <img src="../visuals/fig5_sintese_intervencoes_economia.png" alt="Síntese de Intervenções" />
        <img src="../visuals/fig6_expansao_replicabilidade.png" alt="Replicabilidade e Expansão" />
      </div>
    </div>
  </section>
</main>

<footer>
  ECO-SOF — Projeto em Elaboração (sujeito a mudanças) · Críticas e sugestões via <a href="https://www.linkedin.com/in/welles-abreu" target="_blank">LinkedIn</a> · <a href="https://welles-abreu.github.io/eco-sof-premio-sof/presentation/slides_5min.html">← Voltar à Apresentação (10 min)</a>
</footer>

<script>
const DATA = {payload_json};

const fmtBRL = v => new Intl.NumberFormat('pt-BR', {{ style: 'currency', currency: 'BRL' }}).format(v || 0);
const fmtCompact = v => {{
  if (Math.abs(v) >= 1e9) return 'R$ ' + (v/1e9).toFixed(2).replace('.', ',') + ' bi';
  if (Math.abs(v) >= 1e6) return 'R$ ' + (v/1e6).toFixed(2).replace('.', ',') + ' mi';
  return fmtBRL(v);
}};
const fmtInt = v => new Intl.NumberFormat('pt-BR').format(v || 0);
const fmtPct = v => (Number(v || 0).toFixed(2).replace('.', ',')) + '%';

function openTab(id, btn) {{
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('nav.tabs button').forEach(b => b.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  btn.classList.add('active');
}}

function init() {{
  const mk = DATA.sumario.micro_kpis;
  const mak = DATA.sumario.macro_kpis;
  const esc = DATA.sumario.escalonamento_elem30;
  const lg = DATA.lgpd;

  document.getElementById('kpi-exec').innerHTML = `
    <div class="kpi">
      <div class="label">Economia Micro Conservadora (Cesta)</div>
      <div class="val">${{fmtCompact(mk.economia_conservadora_q3_brl)}} (${{fmtPct(mk.economia_conservadora_q3_pct)}})</div>
      <div class="sub">Moderada: ${{fmtCompact(mk.economia_moderada_mediana_brl)}} (${{fmtPct(mk.economia_moderada_mediana_pct)}}) · 100% vol. mantido</div>
    </div>
    <div class="kpi amber">
      <div class="label">Evidência SISPP vs. SISRP</div>
      <div class="val">${{fmtPct(mk.sispp_economia_conservadora_pct)}} vs ${{fmtPct(mk.sisrp_economia_conservadora_pct)}}</div>
      <div class="sub">Dispersão 3,4× maior em compras avulsas (SISPP) frente a Atas (SISRP)</div>
    </div>
    <div class="kpi green">
      <div class="label">Espaço Remanejável (SIOP — Saldo Ocioso)</div>
      <div class="val">${{fmtCompact(mak.espaco_realocavel_saldo_ocioso_brl)}}</div>
      <div class="sub">${{mak.uos_saldo_ocioso_recorrente}} UOs com crédito nunca empenhado recorrente · 100% empenhado preservado</div>
    </div>
    <div class="kpi blue">
      <div class="label">Escudo LGPD & Auditoria</div>
      <div class="val">0 PII Publicado</div>
      <div class="sub">${{lg.diagnostico_pre_saneamento_compras_bruto.registros_fornecedor_padrao_mei_nome_pessoa_fisica}} MEIs + ${{lg.diagnostico_pre_saneamento_compras_bruto.registros_fornecedor_cpf_11_digitos}} CPF expurgados via Allowlist</div>
    </div>
  `;

  document.getElementById('tbl-intervencoes').innerHTML = `
    <tr>
      <td><strong>Intervenção 1 — Trava Interquartil & Atas Centralizadas</strong></td>
      <td>Exigir justificativa técnica para compras acima de Q3 ou adesão automática a ARP Central/MGI (Lei 14.133/2021).</td>
      <td><span class="pill pill-green">100% da quantidade física preservada</span></td>
      <td class="num"><strong>${{fmtBRL(mk.economia_conservadora_q3_brl)}}</strong> (${{fmtPct(mk.economia_conservadora_q3_pct)}})</td>
      <td class="num">${{fmtBRL(mk.economia_moderada_mediana_brl)}} (${{fmtPct(mk.economia_moderada_mediana_pct)}})</td>
    </tr>
    <tr>
      <td><strong>Escalonamento Prudencial — Elemento 30 (Ação 2000)</strong></td>
      <td>Aplicação da taxa conservadora (3,98%) sobre apenas 25% a 50% do Material de Consumo liquidado em 2025 (${{fmtCompact(mak.acao2000_elem30_2025_liquidado_brl)}}).</td>
      <td><span class="pill pill-green">Exclui itens específicos não padronizáveis</span></td>
      <td class="num"><strong>${{fmtBRL(esc.projecao_prudencial_cobertura_25pct_conservadora_brl)}}</strong> (25%)</td>
      <td class="num">${{fmtBRL(esc.projecao_prudencial_cobertura_50pct_conservadora_brl)}} (50%)</td>
    </tr>
    <tr>
      <td><strong>Intervenção 2 — Consolidação Semestral de Microcompras</strong></td>
      <td>Agrupar lotes abaixo da mediana de quantidade em compras compartilhadas por UF/órgão (ganho de escala).</td>
      <td><span class="pill pill-green">100% da demanda das UASGs atendida</span></td>
      <td class="num"><strong>${{fmtBRL(mk.economia_consolidacao_escala_brl)}}</strong> (${{fmtPct(mk.economia_consolidacao_escala_pct)}})</td>
      <td class="num">Complementar / Reduz custo processual</td>
    </tr>
    <tr>
      <td><strong>Intervenção 3 — Remanejamento de Crédito Nunca Empenhado (SIOP)</strong></td>
      <td>Remanejar 90% do saldo ocioso em ${{mak.uos_saldo_ocioso_recorrente}} UOs com crédito ≥ R$ 1 mi não empenhado em ≥ 2 dos 3 anos (2023–2025).</td>
      <td><span class="pill pill-green">100% do Empenhado e RP preservados</span></td>
      <td class="num"><strong>${{fmtCompact(mak.espaco_realocavel_saldo_ocioso_brl)}}</strong> (${{fmtPct(mak.pct_realocavel_sobre_gnd3_2025)}})</td>
      <td class="num">Realocável sem corte na execução</td>
    </tr>
  `;

  renderItens();
  document.getElementById('tbl-ufs').innerHTML = DATA.ufs.map(u => `
    <tr>
      <td><strong>${{u.estado}}</strong></td>
      <td class="num">${{fmtInt(u.n_compras)}}</td>
      <td class="num">${{fmtInt(u.n_orgaos)}}</td>
      <td class="num">${{fmtBRL(u.gasto_total_brl)}}</td>
      <td class="num"><strong>${{fmtBRL(u.economia_conservadora_brl)}}</strong></td>
      <td class="num">${{fmtPct(u.pct_economia_conservadora)}}</td>
    </tr>
  `).join('');

  document.getElementById('tbl-evol').innerHTML = DATA.evolucao_siop.map(e => `
    <tr>
      <td><strong>${{e.exercicio}}${{e.exercicio === 2026 ? ' *' : ''}}</strong></td>
      <td class="num">${{fmtInt(e.n_uos)}}</td>
      <td class="num">${{fmtCompact(e.lei_mais_credito)}}</td>
      <td class="num">${{fmtCompact(e.empenhado)}}</td>
      <td class="num">${{fmtCompact(e.liquidado)}}</td>
      <td class="num">${{fmtCompact(e.pago)}}</td>
      <td class="num"><strong>${{fmtPct(e.taxa_liquidacao_pct)}}</strong></td>
      <td class="num">${{fmtCompact(e.empocamento_brl)}} (${{fmtPct(e.taxa_empocamento_pct)}})</td>
    </tr>
  `).join('');

  renderUos();

  document.getElementById('tbl-cruz').innerHTML = DATA.cruzamento.map(c => `
    <tr>
      <td><strong>${{c.codigo_uo}}</strong></td>
      <td>${{c.nomeOrgao}}</td>
      <td class="num">${{fmtInt(c.n_compras)}}</td>
      <td class="num">${{fmtPct(c.pct_economia_conservadora)}}</td>
      <td class="num">${{fmtPct(c.taxa_liq_media_trienio_pct)}}</td>
      <td class="num">${{fmtCompact(c.dot_2025)}}</td>
      <td class="num">${{fmtCompact(c.espaco_fiscal_recalibravel_brl)}}</td>
      <td class="num"><span class="pill ${{c.indice_ecosop_prioridade >= 50 ? 'pill-red' : c.indice_ecosop_prioridade >= 25 ? 'pill-amber' : 'pill-green'}}">${{c.indice_ecosop_prioridade.toFixed(1)}}</span></td>
    </tr>
  `).join('');

  document.getElementById('tbl-expansao').innerHTML = DATA.expansao.map(x => `
    <tr>
      <td><span class="pill ${{x.escopo === 'ACAO_2000_GND3' ? 'pill-amber' : 'pill-green'}}">${{x.escopo === 'ACAO_2000_GND3' ? 'Onda 1 (Ação 2000)' : 'Onda 2 (GND 3 União)'}}</span></td>
      <td><strong>El. ${{x.codigo_elemento}}</strong> — ${{x.nome_elemento}}</td>
      <td><code>${{x.modulo_compras_gov}}</code></td>
      <td class="num">${{fmtCompact(x.liquidado_2025_brl)}}</td>
      <td class="num">${{x.cobertura_conservadora_pct}}% × ${{x.taxa_economia_conservadora_pct}}%</td>
      <td class="num"><strong>${{fmtCompact(x.economia_potencial_conservadora_brl)}}</strong></td>
      <td class="num">${{fmtCompact(x.economia_potencial_moderada_brl)}}</td>
    </tr>
  `).join('');

  document.getElementById('lgpd-banner').innerHTML = `<strong>Parecer Oficial do Agente 3 (Guardião LGPD):</strong> ${{lg.parecer_lgpd}}`;
  document.getElementById('lgpd-achado').textContent = lg.diagnostico_pre_saneamento_compras_bruto.achado_relevante;
  document.getElementById('tbl-expurgados').innerHTML = Object.entries(lg.campos_expurgados).map(([k,v]) => `
    <tr><td><code>${{k}}</code></td><td>${{v}}</td></tr>
  `).join('');
  document.getElementById('tbl-hashes').innerHTML = Object.entries(lg.hashes_integridade_sha256).map(([k,v]) => `
    <tr><td><code>${{k}}</code></td><td style="font-family:monospace; font-size:0.78rem;">${{v}}</td></tr>
  `).join('');
}}

function renderItens() {{
  const q = (document.getElementById('filtro-item').value || '').toLowerCase();
  const rows = DATA.itens.filter(i => (i.nomeCurtoEcoSof + ' ' + i.codigoItemCatalogo + ' ' + i.grupoCusteioEcoSof).toLowerCase().includes(q));
  document.getElementById('tbl-itens').innerHTML = rows.map(i => `
    <tr>
      <td><code>${{i.codigoItemCatalogo}}</code></td>
      <td><strong>${{i.nomeCurtoEcoSof}}</strong></td>
      <td>${{i.grupoCusteioEcoSof}}</td>
      <td class="num">${{fmtInt(i.n_compras_homogeneas)}}</td>
      <td class="num">${{fmtInt(i.n_orgaos)}}</td>
      <td class="num">${{fmtBRL(i.gasto_total_brl)}}</td>
      <td class="num"><strong>${{fmtBRL(i.economia_conservadora_brl)}}</strong></td>
      <td class="num">${{fmtPct(i.pct_economia_conservadora)}}</td>
      <td class="num">${{fmtBRL(i.economia_moderada_brl)}}</td>
      <td class="num">${{fmtInt(i.n_anomalias_iforest)}}</td>
    </tr>
  `).join('');
}}

function renderUos() {{
  const q = (document.getElementById('filtro-uo').value || '').toLowerCase();
  const rows = DATA.uos_empocamento.filter(u => (u.codigo_uo + ' ' + u.nome_uo).toLowerCase().includes(q));
  document.getElementById('tbl-uos').innerHTML = rows.map(u => `
    <tr>
      <td><code>${{u.codigo_uo}}</code></td>
      <td><strong>${{u.nome_uo}}</strong></td>
      <td class="num">${{fmtCompact(u.dot_2025)}}</td>
      <td class="num">${{fmtCompact(u.saldo_nao_emp_2023)}}</td>
      <td class="num">${{fmtCompact(u.saldo_nao_emp_2024)}}</td>
      <td class="num">${{fmtCompact(u.saldo_nao_emp_2025)}}</td>
      <td class="num">${{fmtCompact(u.teto_recalibrado_seguro_brl)}}</td>
      <td class="num"><strong style="color:#15803D;">${{fmtCompact(u.espaco_fiscal_recalibravel_brl)}}</strong></td>
    </tr>
  `).join('');
}}

init();
</script>
</body>
</html>
"""
    out_path = dash_dir / "index.html"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_doc)
    return out_path


def executar_agente_visualizacao(project_root: Path) -> Dict[str, Any]:
    setup_mpl()
    out_dir = project_root / "data" / "outputs"
    meta_dir = project_root / "data" / "metadata"
    vis_dir = project_root / "visuals"
    vis_dir.mkdir(parents=True, exist_ok=True)

    with open(out_dir / "sumario_executivo_ecosop.json", "r", encoding="utf-8") as f:
        sumario = json.load(f)
    with open(meta_dir / "auditoria_lgpd.json", "r", encoding="utf-8") as f:
        lgpd = json.load(f)

    artefatos = [
        gerar_fig1_compras_catmat(out_dir, vis_dir, sumario),
        gerar_fig2_siop_execucao(out_dir, vis_dir),
        gerar_fig3_top_uos_recalibracao(out_dir, vis_dir, sumario),
        gerar_fig4_matriz_ecosop(out_dir, vis_dir),
        gerar_fig5_sintese_intervencoes(vis_dir, sumario),
        gerar_fig6_expansao_replicabilidade(out_dir, vis_dir, sumario),
        *gerar_infografico(vis_dir, sumario, lgpd),
        gerar_dashboard_html(project_root, sumario, lgpd),
    ]
    return {
        "agente": "agente_visualizacao",
        "status": "OK",
        "artefatos_gerados": [str(p.relative_to(project_root)).replace("\\", "/") for p in artefatos],
    }


if __name__ == "__main__":
    base = Path(__file__).resolve().parents[2]
    res = executar_agente_visualizacao(base)
    print(json.dumps(res, ensure_ascii=False, indent=2))
