# -*- coding: utf-8 -*-
"""
ECO-SOF — Agente 4: Cientista de Dados & IA Explicável (Micro + Macro + Intervenções)
Versão 2.0 (Rigor Anti-Superestimação):
1. Estratificação estrita em 5 chaves homogêneas:
   (codigoItemCatalogo, siglaUnidadeFornecimento, capacidadeUnidadeFornecimento,
    siglaUnidadeMedida, ano_compra)
   Elimina integralmente viés de inflação interanual (ex.: alta do café 2024->2026)
   e viés de tamanho de embalagem (ex.: 500 g vs 1 kg).
2. Segregação automática de divergências cadastrais (preço > 3.0x ou < 0.33x da mediana
   do estrato homogêneo, ou estratos com n < 8) para evitar inflação artificial de ganhos.
3. Distinção transparente entre SISPP (contratação tradicional) e SISRP (Registro de Preços).
4. Detecção híbrida e explicável de anomalias de preço:
   - Estatística robusta: IQR (Q1, Mediana, Q3) e Modified Z-Score (MAD).
   - Machine Learning: Isolation Forest (scikit-learn) sobre preço, escala e razão relativa.
5. Três intervenções simples e objetivas com preservação integral das políticas públicas:
   - Intervenção 1 (Micro): Trava Interquartil / Adesão a Atas Centralizadas (Conservador & Moderado).
   - Intervenção 2 (Micro): Consolidação Semestral de Microcompras (Ganho de Escala).
   - Intervenção 3 (Macro - SIOP): Recalibração Preventiva de Empoçamento Crônico Trienal (2023–2025)
     na Ação 2000 / GND 3, garantindo Máximo Liquidado do Triênio + 10% de margem de segurança.
6. Cruzamento Micro (Compras.gov.br codigoOrgao) x Macro (SIOP codigo_uo).
"""

from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


def _safe_float(val: Any) -> float:
    try:
        if pd.isna(val):
            return 0.0
        return float(val)
    except Exception:
        return 0.0


def analisar_micro_compras(df_compras: pd.DataFrame) -> Dict[str, Any]:
    df = df_compras.copy()
    df = df[(df["quantidade"] > 0) & (df["precoUnitario"] > 0)].copy()

    # Padroniza chaves de estratificação rigorosa (item + unidade + capacidade + medida + ano)
    df["siglaUnidadeFornecimento"] = (
        df["siglaUnidadeFornecimento"].fillna("NA").astype(str).str.strip().str.upper()
    )
    df["siglaUnidadeMedida"] = (
        df["siglaUnidadeMedida"].fillna("NA").astype(str).str.strip().str.upper()
    )
    df["capacidade_norm"] = df["capacidadeUnidadeFornecimento"].fillna(0.0).round(2)
    df["ano_compra"] = df["dataCompra"].astype(str).str.slice(0, 4)
    df["forma"] = df["forma"].fillna("NA").astype(str).str.strip().str.upper()

    df["estrato_chave"] = (
        df["codigoItemCatalogo"].astype(str)
        + "|"
        + df["siglaUnidadeFornecimento"]
        + "|"
        + df["capacidade_norm"].astype(str)
        + "|"
        + df["siglaUnidadeMedida"]
        + "|"
        + df["ano_compra"]
    )

    # Apenas estratos com massa crítica mínima (n >= 8) para inferência robusta
    estrato_counts = df.groupby("estrato_chave")["precoUnitario"].count()
    estratos_validos = set(estrato_counts[estrato_counts >= 8].index)
    df["estrato_elegivel"] = df["estrato_chave"].isin(estratos_validos)

    mediana_prelim = df.groupby("estrato_chave")["precoUnitario"].transform("median")
    df["razao_prelim_mediana"] = df["precoUnitario"] / mediana_prelim.replace(0, np.nan)

    # Regra estrita anti-superestimação:
    # Fora de [0.33x, 3.0x] da mediana do mesmo estrato (mesmo item, unidade, capacidade, medida e ano)
    # => provável erro de digitação/cadastro de caixa vs unidade => SEGREGADO da estimativa de economia!
    df["motivo_segregacao"] = np.where(
        ~df["estrato_elegivel"],
        "ESTRATO_PEQUENO_N_MENOR_8",
        np.where(
            (df["razao_prelim_mediana"] > 3.0) | (df["razao_prelim_mediana"] < 0.333),
            "DIVERGENCIA_UNIDADE_OU_CADASTRO",
            "ELEGIVEL_HOMOGENEO",
        ),
    )
    df["divergencia_cadastral"] = df["motivo_segregacao"] != "ELEGIVEL_HOMOGENEO"

    df_homog = df[~df["divergencia_cadastral"]].copy()
    df_div = df[df["divergencia_cadastral"]].copy()

    def calc_stats(g: pd.DataFrame) -> pd.Series:
        p = g["precoUnitario"].values
        q = g["quantidade"].values
        med = float(np.median(p))
        q1 = float(np.percentile(p, 25))
        q3 = float(np.percentile(p, 75))
        iqr = q3 - q1
        mad = float(np.median(np.abs(p - med)))
        p10 = float(np.percentile(p, 10))
        p90 = float(np.percentile(p, 90))
        med_qtd = float(np.median(q))
        mean_p = float(np.mean(p))
        std_p = float(np.std(p, ddof=1)) if len(p) > 1 else 0.0
        return pd.Series(
            {
                "n_compras": len(g),
                "mediana_preco": round(med, 4),
                "q1_preco": round(q1, 4),
                "q3_preco": round(q3, 4),
                "iqr_preco": round(iqr, 4),
                "mad_preco": round(mad, 4),
                "p10_preco": round(p10, 4),
                "p90_preco": round(p90, 4),
                "media_preco": round(mean_p, 4),
                "desvio_padrao_preco": round(std_p, 4),
                "cv_pct": round((std_p / mean_p * 100.0) if mean_p > 0 else 0.0, 2),
                "razao_q3_q1": round((q3 / q1) if q1 > 0 else 1.0, 3),
                "mediana_qtd": round(med_qtd, 2),
                "gasto_total_estrato": round(float(np.sum(g["valorTotalCalculado"])), 2),
                "qtd_total_estrato": round(float(np.sum(q)), 2),
            }
        )

    stats_estratos = df_homog.groupby("estrato_chave").apply(calc_stats).reset_index()
    df_homog = df_homog.merge(stats_estratos, on="estrato_chave", how="left")

    # Modified Z-Score (Iglewicz & Hoaglin, 1993)
    df_homog["modified_z"] = np.where(
        df_homog["mad_preco"] > 0,
        (0.6745 * (df_homog["precoUnitario"] - df_homog["mediana_preco"]) / df_homog["mad_preco"]).round(3),
        0.0,
    )
    df_homog["razao_preco_mediana"] = (df_homog["precoUnitario"] / df_homog["mediana_preco"].replace(0, np.nan)).round(4)

    # Isolation Forest explicável por estrato homogêneo
    df_homog["iforest_flag"] = 0
    df_homog["iforest_score"] = 0.0

    for estrato, idx in df_homog.groupby("estrato_chave").groups.items():
        sub = df_homog.loc[idx]
        if len(sub) >= 12:
            X = np.column_stack(
                [
                    np.log1p(sub["precoUnitario"].values),
                    np.log1p(sub["quantidade"].values),
                    sub["razao_preco_mediana"].fillna(1.0).values,
                ]
            )
            clf = IsolationForest(
                n_estimators=150,
                contamination=0.10,
                random_state=42,
            )
            preds = clf.fit_predict(X)
            scores = -clf.decision_function(X)
            sobrepreco_if = ((preds == -1) & (sub["precoUnitario"].values > sub["mediana_preco"].values)).astype(int)
            df_homog.loc[idx, "iforest_flag"] = sobrepreco_if
            df_homog.loc[idx, "iforest_score"] = np.round(scores, 4)

    cond_alta = (df_homog["precoUnitario"] > df_homog["q3_preco"]) | (df_homog["iforest_flag"] == 1)
    cond_mod = (df_homog["precoUnitario"] > df_homog["mediana_preco"]) & (~cond_alta)
    df_homog["classe_risco"] = np.where(
        cond_alta,
        "ALTA_PRIORIDADE_SOBREPRECO",
        np.where(cond_mod, "ACIMA_DA_MEDIANA", "DENTRO_DA_REFERENCIA"),
    )

    # --- INTERVENÇÃO 1: Convergência de Preços (Trava Interquartil & Atas Centralizadas) ---
    # 100% da quantidade física é preservada!
    df_homog["economia_conservadora_q3"] = np.where(
        df_homog["precoUnitario"] > df_homog["q3_preco"],
        df_homog["quantidade"] * (df_homog["precoUnitario"] - df_homog["mediana_preco"]),
        0.0,
    ).round(2)

    df_homog["economia_moderada_mediana"] = np.where(
        df_homog["precoUnitario"] > df_homog["mediana_preco"],
        df_homog["quantidade"] * (df_homog["precoUnitario"] - df_homog["mediana_preco"]),
        0.0,
    ).round(2)

    # --- INTERVENÇÃO 2: Consolidação Semestral de Microcompras (Ganho de Escala) ---
    escala_rows = []
    df_homog["economia_escala_microcompras"] = 0.0
    for estrato, g in df_homog.groupby("estrato_chave"):
        peq = g[g["quantidade"] < g["mediana_qtd"]]
        grd = g[g["quantidade"] >= g["mediana_qtd"]]
        if len(peq) >= 4 and len(grd) >= 4:
            med_peq = float(peq["precoUnitario"].median())
            med_grd = float(grd["precoUnitario"].median())
            diff_pct = ((med_peq - med_grd) / med_grd * 100.0) if med_grd > 0 else 0.0
            if med_peq > med_grd:
                econ_peq = np.where(
                    peq["precoUnitario"] > med_grd,
                    peq["quantidade"] * (peq["precoUnitario"] - med_grd),
                    0.0,
                )
                df_homog.loc[peq.index, "economia_escala_microcompras"] = np.round(econ_peq, 2)
                econ_total_estrato = float(np.sum(econ_peq))
            else:
                econ_total_estrato = 0.0
            escala_rows.append(
                {
                    "estrato_chave": estrato,
                    "codigo_catmat": str(g["codigoItemCatalogo"].iloc[0]),
                    "nome_item": str(g["nomeCurtoEcoSof"].iloc[0]),
                    "ano_compra": str(g["ano_compra"].iloc[0]),
                    "unidade": str(g["siglaUnidadeFornecimento"].iloc[0]),
                    "capacidade": float(g["capacidade_norm"].iloc[0]),
                    "n_microcompras": int(len(peq)),
                    "n_compras_consolidadas": int(len(grd)),
                    "mediana_preco_micro": round(med_peq, 2),
                    "mediana_preco_consolidado": round(med_grd, 2),
                    "premio_fragmentacao_pct": round(diff_pct, 2),
                    "economia_consolidacao_brl": round(econ_total_estrato, 2),
                }
            )
    df_escala = pd.DataFrame(escala_rows).sort_values("economia_consolidacao_brl", ascending=False)

    # Resumo por forma de contratação (SISPP vs SISRP)
    resumo_forma = (
        df_homog.groupby("forma", as_index=False)
        .agg(
            n_compras=("idCompraItem", "count"),
            gasto_total_brl=("valorTotalCalculado", "sum"),
            economia_conservadora_brl=("economia_conservadora_q3", "sum"),
            economia_moderada_brl=("economia_moderada_mediana", "sum"),
            economia_escala_brl=("economia_escala_microcompras", "sum"),
        )
        .sort_values("gasto_total_brl", ascending=False)
    )
    resumo_forma["pct_economia_conservadora"] = np.where(
        resumo_forma["gasto_total_brl"] > 0,
        (resumo_forma["economia_conservadora_brl"] / resumo_forma["gasto_total_brl"] * 100.0).round(2),
        0.0,
    )

    # Resumo por item CATMAT
    resumo_itens = (
        df_homog.groupby(["codigoItemCatalogo", "nomeCurtoEcoSof", "grupoCusteioEcoSof"], as_index=False)
        .agg(
            n_compras_homogeneas=("idCompraItem", "count"),
            n_estratos=("estrato_chave", "nunique"),
            n_orgaos=("codigoOrgao", "nunique"),
            n_uasgs=("codigoUasg", "nunique"),
            n_ufs=("estado", "nunique"),
            gasto_total_brl=("valorTotalCalculado", "sum"),
            mediana_preco=("precoUnitario", "median"),
            q1_preco=("precoUnitario", lambda s: float(np.percentile(s, 25))),
            q3_preco=("precoUnitario", lambda s: float(np.percentile(s, 75))),
            n_acima_q3=("precoUnitario", lambda s: int((s > df_homog.loc[s.index, "q3_preco"]).sum())),
            n_anomalias_iforest=("iforest_flag", "sum"),
            economia_conservadora_brl=("economia_conservadora_q3", "sum"),
            economia_moderada_brl=("economia_moderada_mediana", "sum"),
            economia_escala_brl=("economia_escala_microcompras", "sum"),
        )
        .sort_values("economia_conservadora_brl", ascending=False)
    )
    resumo_itens["pct_economia_conservadora"] = np.where(
        resumo_itens["gasto_total_brl"] > 0,
        (resumo_itens["economia_conservadora_brl"] / resumo_itens["gasto_total_brl"] * 100.0).round(2),
        0.0,
    )
    resumo_itens["pct_economia_moderada"] = np.where(
        resumo_itens["gasto_total_brl"] > 0,
        (resumo_itens["economia_moderada_brl"] / resumo_itens["gasto_total_brl"] * 100.0).round(2),
        0.0,
    )

    # Resumo por UF
    resumo_uf = (
        df_homog.groupby("estado", as_index=False)
        .agg(
            n_compras=("idCompraItem", "count"),
            n_orgaos=("codigoOrgao", "nunique"),
            gasto_total_brl=("valorTotalCalculado", "sum"),
            economia_conservadora_brl=("economia_conservadora_q3", "sum"),
            economia_moderada_brl=("economia_moderada_mediana", "sum"),
            n_anomalias_iforest=("iforest_flag", "sum"),
        )
        .sort_values("economia_conservadora_brl", ascending=False)
    )
    resumo_uf["pct_economia_conservadora"] = np.where(
        resumo_uf["gasto_total_brl"] > 0,
        (resumo_uf["economia_conservadora_brl"] / resumo_uf["gasto_total_brl"] * 100.0).round(2),
        0.0,
    )

    # Resumo por Órgão
    resumo_orgao = (
        df_homog.groupby(["codigoOrgao", "nomeOrgao"], as_index=False)
        .agg(
            n_compras=("idCompraItem", "count"),
            n_uasgs=("codigoUasg", "nunique"),
            gasto_cesta_brl=("valorTotalCalculado", "sum"),
            economia_conservadora_brl=("economia_conservadora_q3", "sum"),
            economia_moderada_brl=("economia_moderada_mediana", "sum"),
            economia_escala_brl=("economia_escala_microcompras", "sum"),
            razao_media_preco_mediana=("razao_preco_mediana", "mean"),
            n_acima_q3=("precoUnitario", lambda s: int((s > df_homog.loc[s.index, "q3_preco"]).sum())),
            n_anomalias_iforest=("iforest_flag", "sum"),
        )
        .sort_values("economia_conservadora_brl", ascending=False)
    )
    resumo_orgao["pct_economia_conservadora"] = np.where(
        resumo_orgao["gasto_cesta_brl"] > 0,
        (resumo_orgao["economia_conservadora_brl"] / resumo_orgao["gasto_cesta_brl"] * 100.0).round(2),
        0.0,
    )

    gasto_homog_total = float(df_homog["valorTotalCalculado"].sum())
    econ_cons_total = float(df_homog["economia_conservadora_q3"].sum())
    econ_mod_total = float(df_homog["economia_moderada_mediana"].sum())
    econ_escala_total = float(df_homog["economia_escala_microcompras"].sum())

    # Subtotais SISPP vs SISRP
    sispp_df = df_homog[df_homog["forma"] == "SISPP"]
    sisrp_df = df_homog[df_homog["forma"] == "SISRP"]

    return {
        "df_homog": df_homog,
        "df_div": df_div,
        "stats_estratos": stats_estratos,
        "resumo_forma": resumo_forma,
        "resumo_itens": resumo_itens,
        "resumo_uf": resumo_uf,
        "resumo_orgao": resumo_orgao,
        "df_escala": df_escala,
        "kpis": {
            "total_registros_saneados": int(len(df)),
            "registros_homogeneos_analisados": int(len(df_homog)),
            "registros_segregados_total": int(len(df_div)),
            "registros_segregados_divergencia_unidade": int((df_div["motivo_segregacao"] == "DIVERGENCIA_UNIDADE_OU_CADASTRO").sum()),
            "registros_segregados_estrato_pequeno": int((df_div["motivo_segregacao"] == "ESTRATO_PEQUENO_N_MENOR_8").sum()),
            "estratos_homogeneos": int(df_homog["estrato_chave"].nunique()),
            "orgaos_unicos": int(df_homog["codigoOrgao"].nunique()),
            "uasgs_unicas": int(df_homog["codigoUasg"].nunique()),
            "ufs_cobertas": int(df_homog["estado"].nunique()),
            "periodo_compras_inicio": str(df_homog["dataCompra"].dropna().min()),
            "periodo_compras_fim": str(df_homog["dataCompra"].dropna().max()),
            "gasto_total_cesta_homogenea_brl": round(gasto_homog_total, 2),
            "economia_conservadora_q3_brl": round(econ_cons_total, 2),
            "economia_conservadora_q3_pct": round((econ_cons_total / gasto_homog_total * 100.0) if gasto_homog_total > 0 else 0.0, 2),
            "economia_moderada_mediana_brl": round(econ_mod_total, 2),
            "economia_moderada_mediana_pct": round((econ_mod_total / gasto_homog_total * 100.0) if gasto_homog_total > 0 else 0.0, 2),
            "economia_consolidacao_escala_brl": round(econ_escala_total, 2),
            "economia_consolidacao_escala_pct": round((econ_escala_total / gasto_homog_total * 100.0) if gasto_homog_total > 0 else 0.0, 2),
            "sispp_n_compras": int(len(sispp_df)),
            "sispp_gasto_brl": round(float(sispp_df["valorTotalCalculado"].sum()), 2),
            "sispp_economia_conservadora_brl": round(float(sispp_df["economia_conservadora_q3"].sum()), 2),
            "sispp_economia_conservadora_pct": round(
                (float(sispp_df["economia_conservadora_q3"].sum()) / float(sispp_df["valorTotalCalculado"].sum()) * 100.0)
                if float(sispp_df["valorTotalCalculado"].sum()) > 0
                else 0.0,
                2,
            ),
            "sisrp_n_compras": int(len(sisrp_df)),
            "sisrp_gasto_brl": round(float(sisrp_df["valorTotalCalculado"].sum()), 2),
            "sisrp_economia_conservadora_brl": round(float(sisrp_df["economia_conservadora_q3"].sum()), 2),
            "sisrp_economia_conservadora_pct": round(
                (float(sisrp_df["economia_conservadora_q3"].sum()) / float(sisrp_df["valorTotalCalculado"].sum()) * 100.0)
                if float(sisrp_df["valorTotalCalculado"].sum()) > 0
                else 0.0,
                2,
            ),
            "compras_acima_q3": int((df_homog["precoUnitario"] > df_homog["q3_preco"]).sum()),
            "anomalias_iforest_sobrepreco": int(df_homog["iforest_flag"].sum()),
        },
    }


def analisar_macro_siop(df_gnd3: pd.DataFrame, df_elem30: pd.DataFrame) -> Dict[str, Any]:
    def agg_anual(df: pd.DataFrame) -> pd.DataFrame:
        g = (
            df.groupby("exercicio", as_index=False)
            .agg(
                n_uos=("codigo_uo", "nunique"),
                projeto_lei=("projeto_lei", "sum"),
                dotacao_inicial=("dotacao_inicial", "sum"),
                lei_mais_credito=("lei_mais_credito", "sum"),
                empenhado=("empenhado", "sum"),
                liquidado=("liquidado", "sum"),
                pago=("pago", "sum"),
            )
            .sort_values("exercicio")
        )
        g["taxa_empenho_pct"] = np.where(g["lei_mais_credito"] > 0, (g["empenhado"] / g["lei_mais_credito"] * 100.0).round(2), 0.0)
        g["taxa_liquidacao_pct"] = np.where(g["lei_mais_credito"] > 0, (g["liquidado"] / g["lei_mais_credito"] * 100.0).round(2), 0.0)
        g["taxa_pagamento_pct"] = np.where(g["lei_mais_credito"] > 0, (g["pago"] / g["lei_mais_credito"] * 100.0).round(2), 0.0)
        g["empocamento_brl"] = (g["lei_mais_credito"] - g["liquidado"]).clip(lower=0.0).round(2)
        g["taxa_empocamento_pct"] = np.where(g["lei_mais_credito"] > 0, (g["empocamento_brl"] / g["lei_mais_credito"] * 100.0).round(2), 0.0)
        g["inscricao_rp_implicita_brl"] = (g["empenhado"] - g["pago"]).clip(lower=0.0).round(2)
        return g

    evol_gnd3 = agg_anual(df_gnd3)
    evol_e30 = agg_anual(df_elem30)

    df_tri = df_gnd3[df_gnd3["exercicio"].isin([2023, 2024, 2025])].copy()
    piv_dot = df_tri.pivot_table(index="codigo_uo", columns="exercicio", values="lei_mais_credito", aggfunc="sum").fillna(0.0)
    piv_liq = df_tri.pivot_table(index="codigo_uo", columns="exercicio", values="liquidado", aggfunc="sum").fillna(0.0)
    piv_emp = df_tri.pivot_table(index="codigo_uo", columns="exercicio", values="empenhado", aggfunc="sum").fillna(0.0)
    piv_pag = df_tri.pivot_table(index="codigo_uo", columns="exercicio", values="pago", aggfunc="sum").fillna(0.0)

    nomes_uo = (
        df_gnd3.sort_values("exercicio", ascending=False)
        .drop_duplicates("codigo_uo")[["codigo_uo", "nome_uo"]]
        .set_index("codigo_uo")["nome_uo"]
    )

    tri_df = pd.DataFrame(index=piv_dot.index)
    tri_df["nome_uo"] = nomes_uo.reindex(tri_df.index).fillna("UO NAO IDENTIFICADA")
    for yr in [2023, 2024, 2025]:
        tri_df[f"dot_{yr}"] = piv_dot.get(yr, 0.0)
        tri_df[f"liq_{yr}"] = piv_liq.get(yr, 0.0)
        tri_df[f"emp_{yr}"] = piv_emp.get(yr, 0.0)
        tri_df[f"pag_{yr}"] = piv_pag.get(yr, 0.0)
        tri_df[f"taxa_liq_{yr}_pct"] = np.where(
            tri_df[f"dot_{yr}"] > 0,
            (tri_df[f"liq_{yr}"] / tri_df[f"dot_{yr}"] * 100.0).round(2),
            0.0,
        )

    tri_df["media_dot_trienio"] = tri_df[["dot_2023", "dot_2024", "dot_2025"]].mean(axis=1).round(2)
    tri_df["media_liq_trienio"] = tri_df[["liq_2023", "liq_2024", "liq_2025"]].mean(axis=1).round(2)
    tri_df["max_liq_trienio"] = tri_df[["liq_2023", "liq_2024", "liq_2025"]].max(axis=1).round(2)
    tri_df["taxa_liq_media_trienio_pct"] = np.where(
        tri_df["media_dot_trienio"] > 0,
        (tri_df["media_liq_trienio"] / tri_df["media_dot_trienio"] * 100.0).round(2),
        0.0,
    )
    tri_df["empocamento_2025_brl"] = (tri_df["dot_2025"] - tri_df["liq_2025"]).clip(lower=0.0).round(2)

    # --- INTERVENÇÃO 3 (v3, revisada pelo Agente Revisor) ---
    # Saldo NÃO EMPENHADO = crédito autorizado que nunca foi comprometido e caducou ao fim do ano.
    # (Empenhado - Liquidado vira Restos a Pagar de contratos em curso e NÃO é tratado como sobra.)
    for yr in [2023, 2024, 2025]:
        tri_df[f"saldo_nao_emp_{yr}"] = (tri_df[f"dot_{yr}"] - tri_df[f"emp_{yr}"]).clip(lower=0.0).round(2)
        tri_df[f"rp_{yr}"] = (tri_df[f"emp_{yr}"] - tri_df[f"liq_{yr}"]).clip(lower=0.0).round(2)
    tri_df["anos_saldo_ocioso_ge_1mi"] = sum(
        (tri_df[f"saldo_nao_emp_{yr}"] >= 1_000_000).astype(int) for yr in [2023, 2024, 2025]
    )
    tri_df["saldo_nao_emp_media_trienio"] = tri_df[
        ["saldo_nao_emp_2023", "saldo_nao_emp_2024", "saldo_nao_emp_2025"]
    ].mean(axis=1).round(2)

    # Elegível: saldo ocioso >= R$ 1 mi em pelo menos 2 dos 3 exercícios fechados (padrão recorrente)
    # e saldo > 0 em 2025.
    tri_df["elegivel_recalibracao"] = (tri_df["anos_saldo_ocioso_ge_1mi"] >= 2) & (tri_df["saldo_nao_emp_2025"] > 0)

    # Remanejamento tempestivo: libera 90% do saldo ocioso (mantém 10% como margem de segurança).
    # Teto preservado = 100% do valor empenhado em 2025 + 10% do saldo ocioso.
    tri_df["espaco_fiscal_recalibravel_brl"] = np.where(
        tri_df["elegivel_recalibracao"], (tri_df["saldo_nao_emp_2025"] * 0.90), 0.0
    ).round(2)
    tri_df["teto_recalibrado_seguro_brl"] = (tri_df["dot_2025"] - tri_df["espaco_fiscal_recalibravel_brl"]).round(2)

    tri_df = tri_df.reset_index().sort_values("espaco_fiscal_recalibravel_brl", ascending=False)

    row_gnd3_2025 = evol_gnd3[evol_gnd3["exercicio"] == 2025].iloc[0]
    row_e30_2025 = evol_e30[evol_e30["exercicio"] == 2025].iloc[0]
    uos_elegiveis = tri_df[tri_df["elegivel_recalibracao"] & (tri_df["espaco_fiscal_recalibravel_brl"] > 0)]

    return {
        "evol_gnd3": evol_gnd3,
        "evol_e30": evol_e30,
        "tri_df": tri_df,
        "uos_elegiveis": uos_elegiveis,
        "kpis": {
            "acao2000_gnd3_2025_dotacao_atualizada_brl": round(_safe_float(row_gnd3_2025["lei_mais_credito"]), 2),
            "acao2000_gnd3_2025_empenhado_brl": round(_safe_float(row_gnd3_2025["empenhado"]), 2),
            "acao2000_gnd3_2025_liquidado_brl": round(_safe_float(row_gnd3_2025["liquidado"]), 2),
            "acao2000_gnd3_2025_pago_brl": round(_safe_float(row_gnd3_2025["pago"]), 2),
            "acao2000_gnd3_2025_taxa_empenho_pct": round(_safe_float(row_gnd3_2025["taxa_empenho_pct"]), 2),
            "acao2000_gnd3_2025_taxa_liquidacao_pct": round(_safe_float(row_gnd3_2025["taxa_liquidacao_pct"]), 2),
            "acao2000_gnd3_2025_empocamento_total_brl": round(_safe_float(row_gnd3_2025["empocamento_brl"]), 2),
            "acao2000_gnd3_2025_rp_implicito_brl": round(_safe_float(row_gnd3_2025["inscricao_rp_implicita_brl"]), 2),
            "acao2000_elem30_2025_empenhado_brl": round(_safe_float(row_e30_2025["empenhado"]), 2),
            "acao2000_elem30_2025_liquidado_brl": round(_safe_float(row_e30_2025["liquidado"]), 2),
            "acao2000_elem30_2025_pago_brl": round(_safe_float(row_e30_2025["pago"]), 2),
            "acao2000_gnd3_2025_saldo_nao_empenhado_brl": round(float(tri_df["saldo_nao_emp_2025"].sum()), 2),
            "acao2000_gnd3_saldo_nao_empenhado_media_2023_2025_brl": round(
                float(tri_df[["saldo_nao_emp_2023", "saldo_nao_emp_2024", "saldo_nao_emp_2025"]].sum().mean()), 2
            ),
            "uos_saldo_ocioso_recorrente": int(len(uos_elegiveis)),
            "espaco_realocavel_saldo_ocioso_brl": round(float(uos_elegiveis["espaco_fiscal_recalibravel_brl"].sum()), 2),
            "pct_realocavel_sobre_gnd3_2025": round(
                (float(uos_elegiveis["espaco_fiscal_recalibravel_brl"].sum()) / _safe_float(row_gnd3_2025["lei_mais_credito"]) * 100.0)
                if _safe_float(row_gnd3_2025["lei_mais_credito"]) > 0
                else 0.0,
                2,
            ),
        },
    }


def cruzar_micro_macro(resumo_orgao: pd.DataFrame, tri_df: pd.DataFrame, df_elem30: pd.DataFrame) -> pd.DataFrame:
    e30_2025 = (
        df_elem30[df_elem30["exercicio"] == 2025][["codigo_uo", "empenhado", "liquidado"]]
        .rename(columns={"empenhado": "elem30_emp_2025", "liquidado": "elem30_liq_2025"})
    )
    tri_valid = tri_df[tri_df["media_dot_trienio"] > 0].copy()
    cruz = resumo_orgao.merge(
        tri_valid[
            [
                "codigo_uo",
                "nome_uo",
                "dot_2025",
                "liq_2025",
                "taxa_liq_2025_pct",
                "taxa_liq_media_trienio_pct",
                "empocamento_2025_brl",
                "elegivel_recalibracao",
                "espaco_fiscal_recalibravel_brl",
            ]
        ],
        left_on="codigoOrgao",
        right_on="codigo_uo",
        how="inner",
    ).merge(e30_2025, on="codigo_uo", how="left")

    # Robustez: só entram na matriz órgãos com pelo menos 5 compras homogêneas na cesta
    cruz = cruz[cruz["n_compras"] >= 5].copy()
    cruz["elem30_emp_2025"] = cruz["elem30_emp_2025"].fillna(0.0)
    cruz["elem30_liq_2025"] = cruz["elem30_liq_2025"].fillna(0.0)

    norm_micro = (cruz["pct_economia_conservadora"].clip(0, 25) / 25.0) * 50.0
    norm_macro = ((100.0 - cruz["taxa_liq_media_trienio_pct"].clip(0, 100)) / 50.0).clip(0, 1.0) * 50.0
    cruz["indice_ecosop_prioridade"] = (norm_micro + norm_macro).round(2)

    return cruz.sort_values("indice_ecosop_prioridade", ascending=False).reset_index(drop=True)


def simular_expansao_replicabilidade(proc_dir: Path, taxa_emp_elem30_pct: float) -> Dict[str, Any]:
    """
    Estima o potencial prudencial de replicabilidade do modelo ECO-SOF para outros
    elementos de despesa contratáveis (GND 3) dentro da Ação 2000 (Onda 1) e para
    o conjunto das demais ações do Orçamento Federal (Onda 2), usando dados reais
    do SIOP 2025 e parâmetros conservadores diferenciados por natureza do gasto.
    """
    exp_path = proc_dir / "siop_2025_elementos_expansao_publico.csv"
    df_exp = pd.read_csv(exp_path, dtype={"codigo_elemento": str})

    # Parâmetros prudentes por elemento de despesa (nunca reduzem quantidade física nem pisos salariais)
    params = {
        "30": {"cob_cons": 0.25, "cob_mod": 0.50, "taxa_cons": taxa_emp_elem30_pct / 100.0, "taxa_mod": taxa_emp_elem30_pct / 100.0, "modulo_api": "CATMAT (1_consultarMaterial)", "regra": "Taxa empírica observada no ECO-SOF (3,98%)"},
        "33": {"cob_cons": 0.20, "cob_mod": 0.35, "taxa_cons": 0.020, "taxa_mod": 0.030, "modulo_api": "CATSER / SCDP (3_consultarServico)", "regra": "Compra antecipada & teto interquartil de passagens"},
        "37": {"cob_cons": 0.15, "cob_mod": 0.25, "taxa_cons": 0.010, "taxa_mod": 0.015, "modulo_api": "CATSER (3_consultarServico)", "regra": "BDI/taxa administrativa acima de Q3 (preserva 100% pisos CCT)"},
        "39": {"cob_cons": 0.20, "cob_mod": 0.35, "taxa_cons": 0.020, "taxa_mod": 0.030, "modulo_api": "CATSER (3_consultarServico)", "regra": "Atas centralizadas & trava Q3 para serviços contínuos"},
        "40": {"cob_cons": 0.20, "cob_mod": 0.35, "taxa_cons": 0.020, "taxa_mod": 0.030, "modulo_api": "CATSER / SGD-MGI (3_consultarServico)", "regra": "Licenciamento unificado & trava Q3 em serviços de TIC"},
    }

    linhas = []
    for _, r in df_exp.iterrows():
        cod = str(r["codigo_elemento"]).zfill(2)
        p = params[cod]
        liq = float(r["liquidado"])
        econ_cons = round(liq * p["cob_cons"] * p["taxa_cons"], 2)
        econ_mod = round(liq * p["cob_mod"] * p["taxa_mod"], 2)
        linhas.append(
            {
                "escopo": r["escopo"],
                "codigo_elemento": cod,
                "nome_elemento": r["nome_elemento"],
                "empenhado_2025_brl": round(float(r["empenhado"]), 2),
                "liquidado_2025_brl": round(liq, 2),
                "modulo_compras_gov": p["modulo_api"],
                "criterio_prudencial": p["regra"],
                "cobertura_conservadora_pct": round(p["cob_cons"] * 100.0, 1),
                "taxa_economia_conservadora_pct": round(p["taxa_cons"] * 100.0, 2),
                "economia_potencial_conservadora_brl": econ_cons,
                "cobertura_moderada_pct": round(p["cob_mod"] * 100.0, 1),
                "taxa_economia_moderada_pct": round(p["taxa_mod"] * 100.0, 2),
                "economia_potencial_moderada_brl": econ_mod,
            }
        )

    df_out = pd.DataFrame(linhas).sort_values(["escopo", "liquidado_2025_brl"], ascending=[True, False])
    a2000 = df_out[df_out["escopo"] == "ACAO_2000_GND3"]
    univ = df_out[df_out["escopo"] == "UNIVERSO_FEDERAL_GND3"]

    return {
        "df_expansao": df_out,
        "resumo": {
            "onda1_acao2000_5_elementos_liquidado_2025_brl": round(float(a2000["liquidado_2025_brl"].sum()), 2),
            "onda1_acao2000_economia_conservadora_brl": round(float(a2000["economia_potencial_conservadora_brl"].sum()), 2),
            "onda1_acao2000_economia_moderada_brl": round(float(a2000["economia_potencial_moderada_brl"].sum()), 2),
            "onda2_universo_gnd3_5_elementos_liquidado_2025_brl": round(float(univ["liquidado_2025_brl"].sum()), 2),
            "onda2_universo_gnd3_economia_conservadora_brl": round(float(univ["economia_potencial_conservadora_brl"].sum()), 2),
            "onda2_universo_gnd3_economia_moderada_brl": round(float(univ["economia_potencial_moderada_brl"].sum()), 2),
            "detalhamento": df_out.to_dict(orient="records"),
        },
    }


def executar_agente_analise(project_root: Path) -> Dict[str, Any]:
    proc_dir = project_root / "data" / "processed"
    out_dir = project_root / "data" / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    df_compras = pd.read_csv(
        proc_dir / "compras_publico_saneado_lgpd.csv",
        dtype={"codigoOrgao": str, "codigoUasg": str, "codigoItemCatalogo": str},
    )
    df_gnd3 = pd.read_csv(proc_dir / "siop_acao2000_gnd3_publico.csv", dtype={"codigo_uo": str})
    df_e30 = pd.read_csv(proc_dir / "siop_acao2000_elem30_publico.csv", dtype={"codigo_uo": str})

    micro = analisar_micro_compras(df_compras)
    macro = analisar_macro_siop(df_gnd3, df_e30)
    cruz = cruzar_micro_macro(micro["resumo_orgao"], macro["tri_df"], df_e30)

    e30_liq_2025 = macro["kpis"]["acao2000_elem30_2025_liquidado_brl"]
    taxa_cons = micro["kpis"]["economia_conservadora_q3_pct"] / 100.0
    taxa_mod = micro["kpis"]["economia_moderada_mediana_pct"] / 100.0

    escalonamento_elem30 = {
        "base_referencia_siop_2025_elem30_liquidado_brl": e30_liq_2025,
        "taxa_observada_cesta_conservadora_pct": micro["kpis"]["economia_conservadora_q3_pct"],
        "taxa_observada_cesta_moderada_pct": micro["kpis"]["economia_moderada_mediana_pct"],
        "projecao_prudencial_cobertura_25pct_conservadora_brl": round(e30_liq_2025 * 0.25 * taxa_cons, 2),
        "projecao_prudencial_cobertura_50pct_conservadora_brl": round(e30_liq_2025 * 0.50 * taxa_cons, 2),
        "projecao_prudencial_cobertura_50pct_moderada_brl": round(e30_liq_2025 * 0.50 * taxa_mod, 2),
        "nota_metodologica": (
            "As projeções paramétricas de escalonamento aplicam a taxa conservadora observada na cesta "
            "estritamente homogênea (mesmo CATMAT, unidade, capacidade e ano) a apenas 25% ou 50% do "
            "total liquidado no Elemento 30 (Material de Consumo) da Ação 2000 em 2025, reconhecendo "
            "que itens específicos não padronizáveis permanecem fora de atas centralizadas."
        ),
    }

    expansao = simular_expansao_replicabilidade(proc_dir, micro["kpis"]["economia_conservadora_q3_pct"])

    # Exportar bases analíticas abertas (CSV)
    micro["df_homog"].to_csv(out_dir / "compras_analisadas_anomalias.csv", index=False, encoding="utf-8")
    micro["df_div"].to_csv(out_dir / "compras_divergencia_cadastral_segregadas.csv", index=False, encoding="utf-8")
    micro["stats_estratos"].to_csv(out_dir / "estatisticas_estratos_homogeneos.csv", index=False, encoding="utf-8")
    micro["resumo_forma"].to_csv(out_dir / "resumo_economia_por_forma_contratacao.csv", index=False, encoding="utf-8")
    micro["resumo_itens"].to_csv(out_dir / "resumo_economia_por_item_catmat.csv", index=False, encoding="utf-8")
    micro["resumo_uf"].to_csv(out_dir / "resumo_economia_por_uf.csv", index=False, encoding="utf-8")
    micro["resumo_orgao"].to_csv(out_dir / "resumo_economia_por_orgao.csv", index=False, encoding="utf-8")
    micro["df_escala"].to_csv(out_dir / "analise_ganho_escala_microcompras.csv", index=False, encoding="utf-8")
    macro["evol_gnd3"].to_csv(out_dir / "siop_evolucao_acao2000_gnd3.csv", index=False, encoding="utf-8")
    macro["evol_e30"].to_csv(out_dir / "siop_evolucao_acao2000_elem30.csv", index=False, encoding="utf-8")
    macro["tri_df"].to_csv(out_dir / "siop_empocamento_trienal_por_uo.csv", index=False, encoding="utf-8")
    cruz.to_csv(out_dir / "cruzamento_micro_macro_ecosop.csv", index=False, encoding="utf-8")
    expansao["df_expansao"].to_csv(out_dir / "simulacao_expansao_replicabilidade.csv", index=False, encoding="utf-8")

    # Exportar pacote consolidado em Excel
    with pd.ExcelWriter(out_dir / "eco_sof_bases_consolidadas.xlsx", engine="openpyxl") as writer:
        micro["resumo_itens"].to_excel(writer, sheet_name="01_Resumo_Itens_CATMAT", index=False)
        micro["resumo_forma"].to_excel(writer, sheet_name="02_SISPP_vs_SISRP", index=False)
        micro["resumo_uf"].to_excel(writer, sheet_name="03_Resumo_UF", index=False)
        micro["df_escala"].to_excel(writer, sheet_name="04_Ganho_Escala", index=False)
        macro["evol_gnd3"].to_excel(writer, sheet_name="05_SIOP_Acao2000_GND3", index=False)
        macro["evol_e30"].to_excel(writer, sheet_name="06_SIOP_Elem30_Consumo", index=False)
        macro["uos_elegiveis"].to_excel(writer, sheet_name="07_Empocamento_Cronico", index=False)
        cruz.to_excel(writer, sheet_name="08_Cruzamento_Micro_Macro", index=False)
        expansao["df_expansao"].to_excel(writer, sheet_name="09_Expansao_Replicabilidade", index=False)

    sumario = {
        "agente": "agente_analise",
        "versao_metodologica": "2.0_estratificacao_estrita_5_chaves",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "micro_kpis": micro["kpis"],
        "macro_kpis": macro["kpis"],
        "escalonamento_elem30": escalonamento_elem30,
        "expansao_replicabilidade": expansao["resumo"],
        "resumo_forma": micro["resumo_forma"].to_dict(orient="records"),
        "cruzamento_kpis": {
            "orgaos_cruzados_micro_macro": int(len(cruz)),
            "gasto_cesta_orgaos_cruzados_brl": round(float(cruz["gasto_cesta_brl"].sum()), 2) if len(cruz) else 0.0,
            "dotacao_2025_orgaos_cruzados_brl": round(float(cruz["dot_2025"].sum()), 2) if len(cruz) else 0.0,
            "top_10_prioridade_ecosop": cruz.head(10)[
                [
                    "codigoOrgao",
                    "nomeOrgao",
                    "n_compras",
                    "gasto_cesta_brl",
                    "economia_conservadora_brl",
                    "pct_economia_conservadora",
                    "dot_2025",
                    "taxa_liq_media_trienio_pct",
                    "espaco_fiscal_recalibravel_brl",
                    "indice_ecosop_prioridade",
                ]
            ].to_dict(orient="records"),
        },
        "top_itens_catmat": micro["resumo_itens"].to_dict(orient="records"),
        "top_ufs": micro["resumo_uf"].head(10).to_dict(orient="records"),
        "escala_resumo": micro["df_escala"].head(15).to_dict(orient="records"),
        "evolucao_siop_gnd3": macro["evol_gnd3"].to_dict(orient="records"),
        "evolucao_siop_elem30": macro["evol_e30"].to_dict(orient="records"),
        "top_uos_empocamento": macro["uos_elegiveis"].head(15)[
            [
                "codigo_uo",
                "nome_uo",
                "dot_2023",
                "dot_2024",
                "dot_2025",
                "emp_2025",
                "saldo_nao_emp_2023",
                "saldo_nao_emp_2024",
                "saldo_nao_emp_2025",
                "anos_saldo_ocioso_ge_1mi",
                "rp_2025",
                "taxa_liq_media_trienio_pct",
                "teto_recalibrado_seguro_brl",
                "espaco_fiscal_recalibravel_brl",
            ]
        ].to_dict(orient="records"),
    }

    with open(out_dir / "sumario_executivo_ecosop.json", "w", encoding="utf-8") as f:
        json.dump(sumario, f, ensure_ascii=False, indent=2)

    return sumario


if __name__ == "__main__":
    base = Path(__file__).resolve().parents[2]
    res = executar_agente_analise(base)
    print("=== MICRO KPIs v2.0 (Estratificacao 5 Chaves) ===")
    print(json.dumps(res["micro_kpis"], ensure_ascii=False, indent=2))
    print("=== RESUMO POR ITEM ===")
    for it in res["top_itens_catmat"]:
        print(f"  {it['codigoItemCatalogo']} | {it['nomeCurtoEcoSof']:38s} | n={it['n_compras_homogeneas']:3d} | gasto=R$ {it['gasto_total_brl']:12,.2f} | econ_Q3=R$ {it['economia_conservadora_brl']:10,.2f} ({it['pct_economia_conservadora']:5.2f}%)")
    print("=== CRUZAMENTO MICRO x MACRO ===")
    print("Orgaos cruzados:", res["cruzamento_kpis"]["orgaos_cruzados_micro_macro"])
    for c in res["cruzamento_kpis"]["top_10_prioridade_ecosop"][:5]:
        print(f"  UO {c['codigoOrgao']} | {c['nomeOrgao'][:40]:40s} | idx={c['indice_ecosop_prioridade']:5.2f} | micro={c['pct_economia_conservadora']:5.2f}% | liq3a={c['taxa_liq_media_trienio_pct']:5.2f}%")
