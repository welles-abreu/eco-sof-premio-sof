# Relatório de Segurança da Informação e Conformidade LGPD (RIPD Simplificado) — Projeto ECO-SOF

> **[← Voltar à Apresentação Executiva (5 min)](https://welles-abreu.github.io/eco-sof-premio-sof/presentation/slides_5min.html)** · **[Dashboard Interativo](https://welles-abreu.github.io/eco-sof-premio-sof/dashboard/index.html)**

**Responsável Automatizado:** Agente 3 — Guardião LGPD & Segurança da Informação (`src/agents/agente_lgpd.py`)  
**Verificação Independente:** Agente 6 — Auditor / Revisor de Integridade (`src/agents/agente_revisor.py`)  
**Status Final:** **CONFORME — ZERO DADOS PESSOAIS NAS BASES PUBLICADAS**

---

## 1. Fundamentação Legal (Harmonia entre Transparência e Privacidade)

O ECO-SOF concilia duas diretrizes constitucionais e legais complementares:
1. **Lei de Acesso à Informação — LAI ([Lei nº 12.527/2011](https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm)):** transparência ativa de dotações orçamentárias e valores de contratações públicas federais.
2. **Lei Geral de Proteção de Dados Pessoais — LGPD ([Lei nº 13.709/2018](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm)):**
   - **Art. 6º, III (Princípio da Necessidade / Minimização):** limitação do tratamento ao mínimo necessário para a finalidade legítima de análise de eficiência orçamentária;
   - **Art. 7º, § 3º e § 4º:** o tratamento de dados cujo acesso é público deve considerar a finalidade, a boa-fé e o interesse público que justificaram sua disponibilização;
   - **Art. 46 (*Privacy by Design* e Segurança):** adoção de medidas técnicas e administrativas aptas a proteger os dados desde a concepção da arquitetura.

---

## 2. Achado Empírico Real na Auditoria Pré-Saneamento

Mesmo consumindo exclusivamente **APIs oficiais de dados abertos do Governo Federal**, o Agente 3 executou varredura preventiva sobre os **1.800 registros brutos** coletados na API do Compras.gov.br e constatou um risco concreto de exposição indireta de pessoas naturais:

| Indicador Auditado no Arquivo Bruto Local | Ocorrências Detectadas | Ação Executada pelo Agente 3 |
| :--- | :---: | :--- |
| Total de registros coletados na API Compras.gov.br | 1.800 | Deduplicados 27 registros repetidos por `idCompraItem` (1.773 únicos). |
| Fornecedores com padrão de **MEI** (nome civil completo de pessoa física na razão social, ex.: `XX.XXX.XXX NOME COMPLETO`) | **204** | **100% expurgados** via remoção da coluna `nomeFornecedor` (*allowlist*). |
| Fornecedores com identificador de **11 dígitos (CPF)** em `niFornecedor` | **1** | **100% expurgado** via remoção da coluna `niFornecedor` (*allowlist*). |
| E-mails, telefones ou CPFs em campos livres (`objetoCompra`) | 0 | Coluna `objetoCompra` preventivamente expurgada por risco residual em futuras coletas. |
| Registros SIOP (466 GND 3 + 440 Elem. 30) | 0 PII | Dados exclusivamente agregados por Unidade Orçamentária (pessoa jurídica de direito público). |

> **Lição prática para o setor público:** "Dado aberto" não significa "dado isento de cuidado com a LGPD". Como o objetivo do ECO-SOF é avaliar a **eficiência de preço e alocação dos órgãos públicos** (e não fiscalizar fornecedores individuais), manter nomes/CPFs de MEIs violaria o princípio da minimização (Art. 6º, III). A política de *allowlist* elimina 100% desse risco sem perder nenhuma informação necessária à análise orçamentária.

---

## 3. Controles Técnicos de Segurança Implementados

1. **Política Estrita de *Allowlist*:** Apenas 30 colunas institucionais/técnicas autorizadas passam para `data/processed/compras_publico_saneado_lgpd.csv` (mais `valorTotalCalculado`). Os campos `niFornecedor`, `nomeFornecedor`, `objetoCompra` e `descricaoDetalhadaItem` são descartados na origem.
2. **Segregação de Versionamento (`.gitignore`):** O arquivo bruto local `data/raw/compras_pesquisa_preco_bruto_nao_publicar.json` está explicitamente bloqueado no `.gitignore` e **jamais é enviado ao GitHub**.
3. **Scanner Pós-Saneamento *Fail-Closed*:** Após gerar os CSVs públicos, o Agente 3 varre 100% das células textuais com expressões regulares (CPF formatado, e-mail, telefone, padrão MEI). Qualquer ocorrência crítica aborta automaticamente o pipeline.
4. **Validação TLS Estrita na Coleta:** O Agente 2 (`agente_coleta.ps1`) utiliza TLS 1.2+ validado pelo repositório de certificados confiáveis do sistema operacional, sem jamais desabilitar verificação SSL.
5. **Integridade Criptográfica (SHA-256):** Todas as bases públicas saneadas possuem hash SHA-256 registrado em [`data/metadata/auditoria_lgpd.json`](../data/metadata/auditoria_lgpd.json) e conferido independentemente pelo Agente 6:
   - `data/processed/compras_publico_saneado_lgpd.csv`: `24EF78FC81C9DB100077E9D4D4CC8163F2ECECD8AA23F899F2A7705B8FC0CA6E`
   - `data/processed/siop_acao2000_gnd3_publico.csv`: `D462AE61231EEBCEDF5D6C79B1E33ABB5C49D21005A7B2043D0F532946E35F90`
   - `data/processed/siop_acao2000_elem30_publico.csv`: `7EDEA4877E7384F50F8CEA65CB88595126F01C3DBDB1AB3BF4E08F1350A36BE8`

---

## 4. Avaliação de Riscos Residuais (RIPD Simplificado)

| Risco Avaliado | Probabilidade Pós-Controle | Impacto | Mitigação Ativa |
| :--- | :---: | :---: | :--- |
| Reidentificação de pessoa natural (MEI/PF) nas bases do repositório | Nula / Muito Baixa | Baixo | Expurgo definitivo de `niFornecedor`, `nomeFornecedor` e `objetoCompra` + bloqueio Git do bruto. |
| Adulteração silenciosa de dados publicados | Muito Baixa | Médio | Hashes SHA-256 auditados automaticamente pelo Agente 6 + histórico imutável de commits Git. |
| Uso indevido de alertas estatísticos como "acusação" a gestores | Baixa | Médio | Documentação explícita de que alertas IQR/Isolation Forest são subsídios de revisão preventiva e não imputam irregularidade. |
