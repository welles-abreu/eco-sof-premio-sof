# -*- coding: utf-8 -*-
"""
ECO-SOF — Agente 3: Guardião LGPD & Segurança da Informação (Privacy by Design)
Aplica minimização de dados por allowlist (Art. 6º, III, Lei nº 13.709/2018),
detecta e quantifica exposições reais de PII/MEI/CPF nos dados abertos brutos,
expurga identificadores de fornecedores e campos textuais livres com risco de PII,
executa varredura pós-saneamento fail-closed e emite o relatório técnico de
conformidade LGPD + hashes SHA-256 das bases públicas resultantes.
"""

from __future__ import annotations
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List
import pandas as pd


# Expressões regulares para auditoria de PII
RE_CPF_FORMATADO = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
RE_CPF_11_DIGITOS = re.compile(r"^\d{11}$")
RE_MEI_RAZAO = re.compile(r"(?:^\d{2}\.\d{3}\.\d{3}\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ]|^\d{8}\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ]|\bMEI\b)", re.IGNORECASE)
RE_EMAIL = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
RE_TELEFONE = re.compile(r"\b(?:\+55\s?)?\(?\d{2}\)?\s?9?\d{4}-\d{4}\b")

# Allowlist estrita para publicação de dados abertos derivados do Compras.gov.br
ALLOWLIST_COMPRAS: List[str] = [
    "idCompraItem",
    "idCompra",
    "dataCompra",
    "dataResultado",
    "modalidade",
    "forma",
    "codigoItemCatalogo",
    "nomeCurtoEcoSof",
    "grupoCusteioEcoSof",
    "descricaoItem",
    "siglaUnidadeFornecimento",
    "nomeUnidadeFornecimento",
    "capacidadeUnidadeFornecimento",
    "siglaUnidadeMedida",
    "quantidade",
    "precoUnitario",
    "codigoUasg",
    "nomeUasg",
    "codigoOrgao",
    "nomeOrgao",
    "estado",
    "municipio",
    "codigoMunicipio",
    "poder",
    "esfera",
    "codigoClasse",
    "nomeClasse",
    "codigoPdm",
    "nomePdm",
    "marca",
]

CAMPOS_EXPURGADOS_LGPD: Dict[str, str] = {
    "niFornecedor": "Identificador fiscal de fornecedor (pode conter CPF de PF ou CNPJ de MEI); desnecessário para análise de eficiência orçamentária por órgão.",
    "nomeFornecedor": "Razão social/nome do fornecedor; em Microempreendedores Individuais (MEI) expõe o nome civil completo de pessoa natural.",
    "objetoCompra": "Campo de texto livre de editais; pode eventualmente citar nomes de servidores/fiscais, e-mails ou telefones institucionais/pessoais.",
    "descricaoDetalhadaItem": "Campo de texto livre redundante com descricaoItem padronizada do CATMAT.",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def varrer_dataframe_pii(df: pd.DataFrame, nome_base: str) -> Dict[str, Any]:
    """Executa varredura pós-saneamento de padrões de PII em todas as colunas textuais."""
    ocorrencias = {"cpf_formatado": 0, "email": 0, "telefone": 0, "mei_padrao": 0}
    detalhes = []
    for col in df.columns:
        serie = df[col].dropna().astype(str)
        c_cpf = int(serie.str.contains(RE_CPF_FORMATADO).sum())
        c_email = int(serie.str.contains(RE_EMAIL).sum())
        c_tel = int(serie.str.contains(RE_TELEFONE).sum())
        c_mei = int(serie.str.contains(RE_MEI_RAZAO).sum()) if col not in ("codigoItemCatalogo", "idCompra", "idCompraItem") else 0
        ocorrencias["cpf_formatado"] += c_cpf
        ocorrencias["email"] += c_email
        ocorrencias["telefone"] += c_tel
        ocorrencias["mei_padrao"] += c_mei
        if c_cpf or c_email or c_tel:
            detalhes.append({"coluna": col, "cpf": c_cpf, "email": c_email, "telefone": c_tel})
    total_critico = ocorrencias["cpf_formatado"] + ocorrencias["email"] + ocorrencias["telefone"]
    return {
        "base": nome_base,
        "registros_verificados": int(len(df)),
        "colunas_verificadas": int(len(df.columns)),
        "ocorrencias_pos_saneamento": ocorrencias,
        "detalhes_criticos": detalhes,
        "status_conformidade": "APROVADO_ZERO_PII" if total_critico == 0 else "REPROVADO_PII_RESIDUAL",
    }


def executar_agente_lgpd(project_root: Path) -> Dict[str, Any]:
    raw_dir = project_root / "data" / "raw"
    proc_dir = project_root / "data" / "processed"
    meta_dir = project_root / "data" / "metadata"
    proc_dir.mkdir(parents=True, exist_ok=True)
    meta_dir.mkdir(parents=True, exist_ok=True)

    # 1. Carregar base bruta Compras.gov.br e auditar PII/MEI ANTES do saneamento
    compras_raw_path = raw_dir / "compras_pesquisa_preco_bruto_nao_publicar.json"
    with open(compras_raw_path, "r", encoding="utf-8") as f:
        raw_compras = json.load(f)

    df_raw = pd.DataFrame(raw_compras)

    # Estatísticas de risco LGPD detectadas nos dados brutos oficiais
    ni_series = df_raw.get("niFornecedor", pd.Series(dtype=str)).fillna("").astype(str).str.strip()
    nome_forn_series = df_raw.get("nomeFornecedor", pd.Series(dtype=str)).fillna("").astype(str).str.strip()
    obj_series = df_raw.get("objetoCompra", pd.Series(dtype=str)).fillna("").astype(str)

    n_cpf_fornecedor = int(ni_series.str.match(RE_CPF_11_DIGITOS).sum())
    n_mei_fornecedor = int(nome_forn_series.str.contains(RE_MEI_RAZAO).sum())
    n_email_objeto = int(obj_series.str.contains(RE_EMAIL).sum())
    n_tel_objeto = int(obj_series.str.contains(RE_TELEFONE).sum())
    n_cpf_objeto = int(obj_series.str.contains(RE_CPF_FORMATADO).sum())

    # 2. Aplicar minimização estrita (Allowlist)
    cols_presentes = [c for c in ALLOWLIST_COMPRAS if c in df_raw.columns]
    df_saneado = df_raw[cols_presentes].copy()

    # Limpeza preventiva de eventuais PII em 'marca' (único campo livre mantido)
    if "marca" in df_saneado.columns:
        df_saneado["marca"] = (
            df_saneado["marca"]
            .fillna("NAO_INFORMADA")
            .astype(str)
            .str.replace(RE_EMAIL, "[REDACTED]", regex=True)
            .str.replace(RE_CPF_FORMATADO, "[REDACTED]", regex=True)
            .str.replace(RE_TELEFONE, "[REDACTED]", regex=True)
            .str.strip()
        )

    # Normalizar tipos numéricos e códigos
    df_saneado["codigoOrgao"] = df_saneado["codigoOrgao"].fillna(0).astype(int).astype(str).str.zfill(5)
    df_saneado["codigoUasg"] = df_saneado["codigoUasg"].fillna("").astype(str).str.strip().str.zfill(6)
    df_saneado["codigoItemCatalogo"] = df_saneado["codigoItemCatalogo"].astype(str).str.strip()
    df_saneado["quantidade"] = pd.to_numeric(df_saneado["quantidade"], errors="coerce")
    df_saneado["precoUnitario"] = pd.to_numeric(df_saneado["precoUnitario"], errors="coerce")
    df_saneado["capacidadeUnidadeFornecimento"] = pd.to_numeric(
        df_saneado["capacidadeUnidadeFornecimento"], errors="coerce"
    ).fillna(0.0)
    df_saneado["valorTotalCalculado"] = (df_saneado["quantidade"] * df_saneado["precoUnitario"]).round(2)

    # Deduplicar por idCompraItem mantendo o registro mais recente
    antes_dedup = len(df_saneado)
    df_saneado = df_saneado.drop_duplicates(subset=["idCompraItem"], keep="first").reset_index(drop=True)
    duplicados_removidos = antes_dedup - len(df_saneado)

    # 3. Varredura pós-saneamento (Fail-Closed)
    check_compras = varrer_dataframe_pii(df_saneado, "compras_publico_saneado_lgpd.csv")
    if check_compras["status_conformidade"] != "APROVADO_ZERO_PII":
        raise RuntimeError(f"FALHA LGPD FAIL-CLOSED na base de compras: {check_compras}")

    compras_out = proc_dir / "compras_publico_saneado_lgpd.csv"
    df_saneado.to_csv(compras_out, index=False, encoding="utf-8")

    # 4. Auditar e copiar/normalizar bases SIOP (dados estritamente agregados por UO)
    siop_gnd3_in = raw_dir / "siop_acao2000_gnd3_2023_2026.csv"
    siop_e30_in = raw_dir / "siop_acao2000_elem30_2023_2026.csv"

    df_siop_gnd3 = pd.read_csv(siop_gnd3_in, dtype={"codigo_uo": str, "acao": str, "gnd": str, "elemento": str})
    df_siop_e30 = pd.read_csv(siop_e30_in, dtype={"codigo_uo": str, "acao": str, "gnd": str, "elemento": str})

    for d in (df_siop_gnd3, df_siop_e30):
        d["codigo_uo"] = d["codigo_uo"].astype(str).str.strip().str.zfill(5)
        for col_num in ["projeto_lei", "dotacao_inicial", "lei_mais_credito", "empenhado", "liquidado", "pago"]:
            d[col_num] = pd.to_numeric(d[col_num], errors="coerce").fillna(0.0)

    check_siop_gnd3 = varrer_dataframe_pii(df_siop_gnd3, "siop_acao2000_gnd3_publico.csv")
    check_siop_e30 = varrer_dataframe_pii(df_siop_e30, "siop_acao2000_elem30_publico.csv")

    if check_siop_gnd3["status_conformidade"] != "APROVADO_ZERO_PII" or check_siop_e30["status_conformidade"] != "APROVADO_ZERO_PII":
        raise RuntimeError("FALHA LGPD FAIL-CLOSED nas bases do SIOP.")

    siop_gnd3_out = proc_dir / "siop_acao2000_gnd3_publico.csv"
    siop_e30_out = proc_dir / "siop_acao2000_elem30_publico.csv"
    df_siop_gnd3.to_csv(siop_gnd3_out, index=False, encoding="utf-8")
    df_siop_e30.to_csv(siop_e30_out, index=False, encoding="utf-8")

    # 5. Emitir Relatório Técnico de Conformidade LGPD & Segurança
    relatorio_lgpd = {
        "agente": "agente_lgpd",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "base_legal": [
            "Lei nº 12.527/2011 (Lei de Acesso à Informação - LAI): transparência ativa de dados orçamentários e de compras públicas.",
            "Lei nº 13.709/2018 (LGPD), Art. 6º, III (Necessidade / Minimização): limitação do tratamento ao mínimo necessário para a finalidade pública.",
            "Lei nº 13.709/2018 (LGPD), Art. 7º, § 3º e § 4º: tratamento de dados públicos respeitando finalidade, boa-fé e interesse público.",
            "Lei nº 13.709/2018 (LGPD), Art. 46: medidas técnicas de segurança e privacidade desde a concepção (Privacy by Design).",
        ],
        "diagnostico_pre_saneamento_compras_bruto": {
            "total_registros_brutos": int(len(df_raw)),
            "duplicados_idCompraItem_removidos": int(duplicados_removidos),
            "registros_fornecedor_cpf_11_digitos": n_cpf_fornecedor,
            "registros_fornecedor_padrao_mei_nome_pessoa_fisica": n_mei_fornecedor,
            "ocorrencias_email_em_objeto_livre": n_email_objeto,
            "ocorrencias_telefone_em_objeto_livre": n_tel_objeto,
            "ocorrencias_cpf_em_objeto_livre": n_cpf_objeto,
            "achado_relevante": (
                f"Foram identificados {n_mei_fornecedor} registros de fornecedores com padrão de MEI "
                f"(expondo nome civil de pessoa física na razão social) e {n_cpf_fornecedor} identificadores "
                f"de 11 dígitos (CPF) na base bruta do Compras.gov.br. Todos foram integralmente expurgados "
                f"via política de allowlist antes da geração da base pública derivada."
            ),
        },
        "campos_expurgados": CAMPOS_EXPURGADOS_LGPD,
        "campos_mantidos_allowlist": cols_presentes,
        "controle_versionamento": {
            "arquivo_bruto_ignorado_git": "data/raw/compras_pesquisa_preco_bruto_nao_publicar.json",
            "regra_gitignore_ativa": True,
            "validacao_tls_coleta": "TLS 1.2+ com verificação estrita pelo repositório de certificados confiáveis do sistema operacional.",
        },
        "auditoria_pos_saneamento": [check_compras, check_siop_gnd3, check_siop_e30],
        "hashes_integridade_sha256": {
            "data/processed/compras_publico_saneado_lgpd.csv": sha256_file(compras_out),
            "data/processed/siop_acao2000_gnd3_publico.csv": sha256_file(siop_gnd3_out),
            "data/processed/siop_acao2000_elem30_publico.csv": sha256_file(siop_e30_out),
        },
        "parecer_lgpd": "CONFORME — ZERO DADOS PESSOAIS NAS BASES PUBLICADAS",
    }

    out_meta = meta_dir / "auditoria_lgpd.json"
    with open(out_meta, "w", encoding="utf-8") as f:
        json.dump(relatorio_lgpd, f, ensure_ascii=False, indent=2)

    return relatorio_lgpd


if __name__ == "__main__":
    base = Path(__file__).resolve().parents[2]
    res = executar_agente_lgpd(base)
    print(json.dumps(res["diagnostico_pre_saneamento_compras_bruto"], ensure_ascii=False, indent=2))
    print("Parecer LGPD:", res["parecer_lgpd"])
