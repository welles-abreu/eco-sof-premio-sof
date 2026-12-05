# ECO-SOF — Radar Inteligente de Eficiência do Custeio Administrativo

> **[← Voltar à Apresentação Executiva (10 min)](https://welles-abreu.github.io/eco-sof-premio-sof/presentation/slides_5min.html)** · **[Abrir Dashboard Interativo](https://welles-abreu.github.io/eco-sof-premio-sof/dashboard/index.html)** · **[▶ Vídeo Tutorial](https://welles-abreu.github.io/eco-sof-premio-sof/presentation/video_tutorial.html)**
>
> **⚠ Projeto em Elaboração (Beta):** Este repositório apresenta um protótipo em construção, sujeito a revisões e mudanças metodológicas, com a finalidade de receber críticas construtivas e sugestões de melhoria. Canal aberto para feedback via **[LinkedIn (Welles Matias de Abreu)](https://www.linkedin.com/in/welles-abreu)** ou [GitHub Issues](https://github.com/welles-abreu/eco-sof-premio-sof/issues).

[![Prêmio SOF](https://img.shields.io/badge/Pr%C3%AAmio%20SOF-Solu%C3%A7%C3%B5es%20em%20Dados%20Or%C3%A7ament%C3%A1rios-0F294A?style=flat-square)](docs/PROPOSTA_PREMIO_SOF.md)
[![LGPD](https://img.shields.io/badge/LGPD%20%26%20LAI-0%20PII%20Publicado-0F766E?style=flat-square)](docs/RELATORIO_LGPD_SEGURANCA.md)
[![Dados Oficiais](https://img.shields.io/badge/Dados%20Oficiais-SIOP%20%2B%20Compras.gov.br%20(2023--2026)-1E5AA8?style=flat-square)](data/metadata/manifesto_coleta.json)
[![Multiagentes](https://img.shields.io/badge/Arquitetura-6%20Agentes%20Especialistas-15803D?style=flat-square)](AGENTS.md)

Solução aberta, simples, inédita e 100% auditável voltada ao **Prêmio SOF (SOF/MPO & ENAP — Categoria Soluções em Dados Orçamentários)**. O **ECO-SOF** cruza **Dados Abertos do Orçamento Federal (SIOP — Ação 2000 / GND 3)** com **Preços Praticados no Compras.gov.br (CATMAT)** por meio de uma **arquitetura de 6 Agentes Especialistas**, propondo intervenções objetivas de economia e espaço fiscal com **0% de corte em políticas públicas finalísticas**.

![Infográfico Completo do Processo Multiagentes ECO-SOF](visuals/infografico_processo_ecosop.png)

---

## Principais Resultados (Dados Oficiais Reais 2023–2026)

| Dimensão | Achado Real (APIs Oficiais) | Intervenção Objetiva (0% Corte Finalístico) | Impacto Estimado |
| :--- | :--- | :--- | :--- |
| **Micro — Preços (Compras.gov.br)** | 1.422 compras federais estritamente homogêneas (268 órgãos, 27 UFs, R$ 101,35 mi). Compras avulsas (`SISPP`) têm dispersão **3,4× maior** (9,73%) que Atas (`SISRP`, 2,90%). | **Trava Interquartil (Q3 → Mediana) & Adesão a Atas Centralizadas** (Lei nº 14.133/2021), preservando **100% da quantidade física**. | **R$ 4,03 mi (3,98%)** conservador · **R$ 6,51 mi (6,43%)** moderado. Escalonamento prudencial (25%–50% do Elem. 30 / Ação 2000): **R$ 2,88 mi a R$ 5,76 mi/ano**. |
| **Micro — Escala** | Microcompras pagam prêmios de fragmentação de 8% a 58% frente a lotes consolidados no mesmo estrato/ano. | **Consolidação Semestral por UF/Órgão** (100% da demanda atendida). | **R$ 490,85 mil (0,48%)** adicionais na cesta + redução de custo processual. |
| **Macro — Alocação (SIOP)** | Na Ação 2000 / GND 3 (2025), dotação de **R$ 12,55 bi** e empenho de **98,93%** (**R$ 134,37 mi** nunca empenhados que caducaram; R$ 2,85 bi em Restos a Pagar de contratos em curso). **14 UOs** tiveram saldo ocioso ≥ R$ 1 mi em ≥ 2 dos 3 anos fechados (2023–2025). | **Remanejamento Tempestivo de Crédito Ocioso**, liberando 90% do saldo nunca empenhado e preservando **100% do empenhado e dos Restos a Pagar**. | **R$ 66,86 milhões (0,53%)** em crédito realocável antes do fim do exercício sem cortar execução real. |
| **Segurança & LGPD** | Auditoria pré-saneamento flagrou **204 MEIs (com nome civil de PF)** e **1 CPF** nos 1.800 registros brutos oficiais. | Minimização por *allowlist* (Art. 6º, III LGPD) + `.gitignore` + scanner *fail-closed* + SHA-256. | **0 PII publicado** (conformidade plena LAI + LGPD). |
| **Replicabilidade (Outros Gastos)** | Mesmo modelo aplicado aos 5 elementos contratáveis do GND 3 (SIOP 2025): `30`, `33`, `37`, `39` e `40`. | **Onda 1 (Ação 2000 = R$ 8,84 bi)** e **Onda 2 (Universo GND 3 = R$ 84,43 bi)** com parâmetros prudentes. | **R$ 28,99–73,69 mi/ano** (Ação 2000) · **R$ 471,51 mi–R$ 1,06 bi/ano** (GND 3 União). |

---

## Navegação Rápida por Todos os Entregáveis

- **Proposta para o Prêmio SOF:** [`docs/PROPOSTA_PREMIO_SOF.md`](docs/PROPOSTA_PREMIO_SOF.md)
- **Relatório Técnico Completo:** [`docs/RELATORIO_COMPLETO.md`](docs/RELATORIO_COMPLETO.md)
- **Apresentação para 5 Minutos:** [`presentation/APRESENTACAO_5_MINUTOS.md`](presentation/APRESENTACAO_5_MINUTOS.md) · **Deck Interativo com Cronômetro:** [`presentation/slides_5min.html`](presentation/slides_5min.html)
- **Arquitetura Multiagentes Especialistas:** [`AGENTS.md`](AGENTS.md) e [`agentes.md`](agentes.md)
- **Glossário Conceitual e Dicionário de Dados:** [`docs/GLOSSARIO_DE_DADOS.md`](docs/GLOSSARIO_DE_DADOS.md)
- **Relatório de Segurança e LGPD (RIPD Simplificado):** [`docs/RELATORIO_LGPD_SEGURANCA.md`](docs/RELATORIO_LGPD_SEGURANCA.md)
- **Parecer do Agente Revisor Independente:** [`docs/PARECER_AGENTE_REVISOR.md`](docs/PARECER_AGENTE_REVISOR.md)
- **Dashboard Interativo HTML5 (funciona offline):** [`dashboard/index.html`](dashboard/index.html)
- **Infográfico Completo do Processo:** [`visuals/infografico_processo_ecosop.png`](visuals/infografico_processo_ecosop.png) · [`visuals/infografico_processo_ecosop.svg`](visuals/infografico_processo_ecosop.svg)
- **Bases de Dados Abertas (Saneadas e Analíticas):** [`data/processed/`](data/processed/) · [`data/outputs/`](data/outputs/) · [`data/outputs/eco_sof_bases_consolidadas.xlsx`](data/outputs/eco_sof_bases_consolidadas.xlsx)

---

## Estrutura do Repositório

```text
eco-sof-premio-sof/
├── AGENTS.md / agentes.md           # Especificação dos 6 agentes especialistas
├── README.md                        # Visão geral e guia de reprodução
├── requirements.txt                 # Dependências Python 100% open-source
├── src/
│   ├── main.py                      # Orquestrador do pipeline multiagentes
│   └── agents/
│       ├── agente_orcamento.py      # Agente 1: Arquiteto Orçamentário (SOF)
│       ├── agente_coleta.ps1        # Agente 2: Coletor TLS-nativo SIOP + Compras.gov.br
│       ├── agente_lgpd.py           # Agente 3: Guardião LGPD & Segurança (Privacy by Design)
│       ├── agente_analise.py        # Agente 4: Cientista de Dados & IA Explicável
│       ├── agente_visualizacao.py   # Agente 5: Gráficos 300 DPI, Infográfico e Dashboard
│       └── agente_revisor.py        # Agente 6: Auditor / Revisor Independente
├── data/
│   ├── metadata/                    # Manifesto SHA-256, auditoria LGPD e parecer do revisor
│   ├── processed/                   # Bases públicas saneadas (0 PII)
│   └── outputs/                     # 12 CSVs analíticos, Excel 8 abas e JSON mestre
├── visuals/                         # 5 gráficos analíticos + infográfico (PNG e SVG)
├── dashboard/index.html             # Painel interativo HTML5 autocontido
├── presentation/                    # Roteiro 5 min (.md) + Deck interativo (.html)
├── docs/                            # Relatório, Proposta SOF, Glossário, LGPD e Parecer
└── tests/test_ecosop.py             # Suíte de testes automatizados de integridade
```

---

## Como Reproduzir

```bash
# 1. Instalar dependências (Python 3.10+)
pip install -r requirements.txt

# 2. Reproduzir toda a análise, gráficos, infográfico, dashboard e auditoria a partir das bases abertas saneadas:
python src/main.py --pular-lgpd

# 3. (Opcional — Windows/PowerShell com internet) Atualizar dados ao vivo nas APIs oficiais SIOP e Compras.gov.br:
python src/main.py --coletar

# 4. Rodar suíte de testes automatizados:
python -m unittest discover -s tests -v
```

---

## Fontes Oficiais Utilizadas
- **SIOP Dados Abertos (SPARQL — SOF/MPO):** https://www1.siop.planejamento.gov.br/sparql/ ([Documentação](https://www1.siop.planejamento.gov.br/siopdoc/doku.php/acesso_publico:dados_abertos))
- **API Compras.gov.br (SEGES/MGI):** https://dadosabertos.compras.gov.br/swagger-ui/index.html
- **Legislação de Referência:** [Lei nº 14.133/2021](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm) · [LGPD — Lei nº 13.709/2018](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm) · [LAI — Lei nº 12.527/2011](https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm) · [Lei nº 4.320/1964](https://www.planalto.gov.br/ccivil_03/leis/l4320.htm)
