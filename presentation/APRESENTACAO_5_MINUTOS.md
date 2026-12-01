# Apresentação Executiva — 5 Minutos Exatos (Prêmio SOF)

**Projeto:** **ECO-SOF — Radar Inteligente de Eficiência do Custeio Administrativo**  
**Tempo Total:** **5 minutos (300 segundos)** · **8 Slides**  
**Versão Interativa com Cronômetro e Gráficos:** [slides_5min.html (GitHub)](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/presentation/slides_5min.html) · [Abrir Deck no Navegador (HTMLPreview)](https://htmlpreview.github.io/?https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/presentation/slides_5min.html)  
**Repositório GitHub (Código, Dados, Dashboard e Relatórios):** [https://github.com/welles-abreu/eco-sof-premio-sof](https://github.com/welles-abreu/eco-sof-premio-sof)

---

## Slide 1 — Título & Propósito (0:00 – 0:25 · 25s)
**Mensagem-chave:** *Como gerar economia real e espaço fiscal no Orçamento Federal sem cortar 1% das políticas públicas finalísticas?*
- **ECO-SOF:** Arquitetura Multiagentes Especialistas integrando **SIOP (Orçamento)** + **Compras.gov.br (Preços Praticados)**.
- **Foco:** Exclusivamente **despesas-meio** — Ação `2000` (Administração da Unidade), GND `3` (Custeio) e Elemento `30` (Material de Consumo).
- **Links diretos:** [Repositório GitHub](https://github.com/welles-abreu/eco-sof-premio-sof) | [Proposta Prêmio SOF](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/docs/PROPOSTA_PREMIO_SOF.md)
- **Fala sugerida (25s):** *"Olá, banca do Prêmio SOF. O ECO-SOF responde a uma pergunta simples: como abrir espaço fiscal e economizar no custeio federal sem prejudicar nenhum serviço ao cidadão? Pela primeira vez, integramos os dados abertos do SIOP com os preços reais do Compras.gov.br usando seis agentes especialistas auditáveis — atuando estritamente na despesa-meio, a Ação 2000."*

---

## Slide 2 — O Problema Duplo (0:25 – 1:00 · 35s)
**Mensagem-chave:** *O orçamento e a ponta da compra não conversam — e o desperdício mora nos dois lados.*
- **Na ponta (Compras.gov.br):** Órgãos federais pagam preços muito dispersos pelo **mesmo item padronizado CATMAT** (mesma embalagem, capacidade e ano). Compras avulsas (`SISPP`) têm dispersão **3,4× maior** que Atas (`SISRP`).
- **No orçamento (SIOP — Ação 2000 / GND 3):** Em 2025, dos **R$ 12,55 bi** autorizados, **98,93%** foram empenhados; os **R$ 2,85 bi** entre empenhado e pago são **Restos a Pagar** de contratos em curso (não sobra), mas **R$ 134,37 mi** nunca foram empenhados e caducaram.
- **Fontes citadas:** [SIOP SPARQL Oficial](https://www1.siop.planejamento.gov.br/sparql/) | [API Compras.gov.br](https://dadosabertos.compras.gov.br/swagger-ui/index.html)
- **Fala sugerida (35s):** *"O diagnóstico com dados oficiais de 2023 a 2026 revela dois vazamentos objetivos no custeio administrativo. Na ponta, órgãos compram exatamente o mesmo café, papel A4 ou água mineral com forte dispersão de preço — sobretudo fora de atas compartilhadas. No macro, na Ação 2000, quase todo o orçamento é empenhado em contratos em curso, mas R$ 134 milhões em 2025 nunca sequer foram empenhados e caducaram."*

---

## Slide 3 — Arquitetura Multiagentes & Escudo LGPD (1:00 – 1:45 · 45s)
**Visual:** Infográfico completo ([`visuals/infografico_processo_ecosop.png`](../visuals/infografico_processo_ecosop.png))
- **6 Agentes Especialistas** ([`AGENTS.md`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/AGENTS.md) / [`agentes.md`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/agentes.md)):
  1. **Arquiteto Orçamentário** (regras SOF + trava de proteção finalística)
  2. **Engenheiro de Coleta** (SIOP SPARQL + Compras.gov.br com TLS estrito e SHA-256)
  3. **Guardião LGPD** (*Privacy by Design*, [Lei nº 13.709/2018](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm) + [LAI nº 12.527/2011](https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm))
  4. **Cientista de Dados & IA Explicável** (Estratificação 5 chaves + IQR/MAD + Isolation Forest)
  5. **Designer de Visualização** (5 gráficos, infográfico e dashboard HTML5)
  6. **Auditor / Revisor Independente** (reconciliação matemática e parecer final)
- **Achado real de LGPD:** Detectamos **204 MEIs (com nome civil de pessoa física)** e **1 CPF** nos 1.800 registros brutos oficiais — **100% expurgados via allowlist** antes da publicação (**0 PII**).
- **Link:** [Relatório LGPD & Segurança](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/docs/RELATORIO_LGPD_SEGURANCA.md)
- **Fala sugerida (45s):** *"Construímos uma cadeia determinística de seis agentes especialistas. Destaco o Agente Guardião LGPD: mesmo usando apenas dados abertos oficiais, ele flagrou 204 MEIs expondo nomes civis e 1 CPF nos registros brutos do Compras.gov.br. Aplicamos minimização por allowlist e scanner fail-closed — publicando zero dados pessoais, com hashes SHA-256 e auditoria independente pelo Agente Revisor."*

---

## Slide 4 — Rigor Metodológico Anti-Superestimação (1:45 – 2:20 · 35s)
**Visual:** Gráfico 1 ([`visuals/fig1_dispersao_economia_catmat.png`](../visuals/fig1_dispersao_economia_catmat.png))
- **Estratificação estrita em 5 chaves:** `CATMAT | Unidade | Capacidade | Medida | Ano` (42 estratos homogêneos; **1.422 compras** em 268 órgãos e 27 UFs).
- **Segregação anti-inflação de ganhos:** **82 divergências cadastrais** (fora de `[0,33×; 3,0×]` da mediana — ex.: caixa lançada como unidade) e **269 estratos pequenos** foram excluídos da soma de economia.
- **IA Explicável:** IQR (352 compras > Q3) + Modified Z-Score (MAD) + **Isolation Forest** (94 anomalias de sobrepreço).
- **Evidência central:** Compras avulsas (`SISPP`) têm **9,73%** de economia potencial conservadora vs. **2,90%** nas Atas (`SISRP`).
- **Link:** [Glossário de Dados](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/docs/GLOSSARIO_DE_DADOS.md)
- **Fala sugerida (35s):** *"Evitamos qualquer exagero numérico: só comparamos exatamente o mesmo item, mesma embalagem, mesma capacidade e mesmo ano, segregando 82 possíveis erros cadastrais. O resultado é sólido e realista: economia conservadora de 3,98% a 6,43% — e uma prova empírica forte: compras avulsas SISPP desperdiçam 9,73%, mais de três vezes acima das atas SISRP."*

---

## Slide 5 — Inovação: A Matriz Micro × Macro ECO-SOF (2:20 – 3:05 · 45s)
**Visual:** Gráfico 4 ([`visuals/fig4_matriz_ecosop_micro_macro.png`](../visuals/fig4_matriz_ecosop_micro_macro.png))
- **Cruzamento inédito:** `codigoOrgao` (Compras.gov.br) = `codigo_uo` (SIOP) em **9 órgãos com ≥ 5 compras homogêneas** (excluídos casos de `n=1`).
- **Intervenção cirúrgica por quadrante (sem corte cego):**
  - *Quadrante 4 (Ação Integrada):* Polícia Federal (`30108`), IMBEL (`52221`), Comando do Exército (`52121`) → Atas centralizadas + gestão de execução/RP.
  - *Quadrante 3 (Foco Macro):* EMBRAPA (`22202`), Aeronáutica (`52111`), EBSERH (`26443`) → Bons preços micro, foco em cronograma de empenho/RP.
  - *Quadrante 1 (Benchmark):* Comando da Marinha (`52131`), Presidência (`20101`), FIOCRUZ (`36201`) → Alta eficiência simultânea (> 88% liq., ≤ 0,52% desvio).
- **Link:** [Base Micro × Macro CSV](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/data/outputs/cruzamento_micro_macro_ecosop.csv)
- **Fala sugerida (45s):** *"O coração inédito do projeto é a Matriz ECO-SOF, cruzando o código do órgão no Compras.gov.br com a Unidade Orçamentária no SIOP para órgãos com amostra robusta. Ela mostra à SOF e à SEGES exatamente onde agir: na Polícia Federal, Exército e IMBEL há oportunidade dupla; já na Marinha e FIOCRUZ vemos referências de eficiência; e na EMBRAPA os preços são ótimos, mas há espaço para melhorar o cronograma de execução."*

---

## Slide 6 — As 3 Intervenções Simples & Economias Sem Corte Finalístico (3:05 – 3:55 · 50s)
**Visual:** Gráfico 5 ([`visuals/fig5_sintese_intervencoes_economia.png`](../visuals/fig5_sintese_intervencoes_economia.png))
1. **Intervenção 1 — Trava Q3 → Mediana & Atas Centralizadas ([Lei nº 14.133/2021](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm)):**
   - **Cesta real (R$ 101,35 mi):** **R$ 4,03 mi (3,98%)** conservador | **R$ 6,51 mi (6,43%)** moderado.
   - **Escalonamento prudencial no Elem. 30 (Ação 2000, R$ 289,49 mi):** **R$ 2,88 mi** (25%) a **R$ 5,76 mi/ano** (50%).
   - *Proteção:* **100% das quantidades físicas preservadas.**
2. **Intervenção 2 — Consolidação Semestral de Microcompras por UF:**
   - **R$ 490,85 mil (0,48%)** adicionais em ganho de escala na cesta + menos pregões repetitivos.
3. **Intervenção 3 — Remanejamento Tempestivo de Crédito Nunca Empenhado (SIOP 2023–2025):**
   - **14 UOs** com saldo ocioso ≥ R$ 1 mi em ≥ 2 dos 3 anos fechados → **R$ 66,86 milhões (0,53%)** realocáveis (90% do saldo não empenhado de 2025).
   - *Proteção:* **Preserva 100% do valor empenhado e dos Restos a Pagar (+ 10% de colchão sobre o saldo).**
- **Fala sugerida (50s):** *"Traduzimos o diagnóstico em três intervenções simples, sem cortar uma única política pública. Primeira: trava interquartil Q3 e adesão a atas centralizadas, economizando R$ 4,03 a R$ 6,51 milhões na cesta — ou R$ 2,88 a R$ 5,76 milhões/ano escalando de forma prudente no Elemento 30 — mantendo 100% do volume físico. Segunda: consolidar microcompras por UF. Terceira: nas 14 UOs que deixam saldo nunca empenhado recorrente, remanejar 90% desse crédito que caducaria — liberando R$ 66,86 milhões sem tocar em um centavo já empenhado."*

---

## Slide 7 — Entrega Aberta, Auditoria e Catálogo Completo de Links Públicos (3:55 – 4:35 · 40s)
**Mensagem-chave:** *Não é um conceito em papel — é um software aberto pronto, testado, auditado e 100% acessível no GitHub.*
- **Programa & Multiagentes:**
  - [Orquestrador `src/main.py`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/src/main.py) · [Pasta dos 6 Agentes (`src/agents/`)](https://github.com/welles-abreu/eco-sof-premio-sof/tree/main/src/agents) · [Testes (`tests/test_ecosop.py`)](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/tests/test_ecosop.py)
  - [`AGENTS.md` (Especificação Técnica)](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/AGENTS.md) · [`agentes.md` (Versão em Português)](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/agentes.md)
- **Bases de Dados Abertas (0 PII) & Metadados SHA-256:**
  - [Bases Saneadas (`data/processed/`)](https://github.com/welles-abreu/eco-sof-premio-sof/tree/main/data/processed) · [Bases Analíticas (`data/outputs/`)](https://github.com/welles-abreu/eco-sof-premio-sof/tree/main/data/outputs)
  - [Excel Consolidado (8 abas)](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/data/outputs/eco_sof_bases_consolidadas.xlsx) · [Sumário JSON](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/data/outputs/sumario_executivo_ecosop.json) · [Metadados & Auditoria (`data/metadata/`)](https://github.com/welles-abreu/eco-sof-premio-sof/tree/main/data/metadata)
- **Visualizações, Infográfico & Dashboard Interativo:**
  - [Dashboard HTML5 (`dashboard/index.html`)](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/dashboard/index.html) · [Abrir Dashboard no Navegador (HTMLPreview)](https://htmlpreview.github.io/?https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/dashboard/index.html)
  - [Infográfico PNG](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/visuals/infografico_processo_ecosop.png) · [Infográfico SVG](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/visuals/infografico_processo_ecosop.svg) · [Galeria dos 5 Gráficos (`visuals/`)](https://github.com/welles-abreu/eco-sof-premio-sof/tree/main/visuals)
- **Documentação Completa & Controle Independente:**
  - [Proposta Prêmio SOF](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/docs/PROPOSTA_PREMIO_SOF.md) · [Relatório Técnico Completo](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/docs/RELATORIO_COMPLETO.md) · [Glossário de Dados](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/docs/GLOSSARIO_DE_DADOS.md)
  - [Relatório LGPD & Segurança](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/docs/RELATORIO_LGPD_SEGURANCA.md) · [Parecer do Agente Revisor (8/8 APROVADO)](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/docs/PARECER_AGENTE_REVISOR.md)
- **Fala sugerida (40s):** *"Tudo o que apresentei está 100% aberto e reproduzível no GitHub com custo zero de licença: scripts de coleta, bases saneadas em CSV e Excel, dashboard interativo, glossário completo, relatório técnico e o parecer do nosso Agente Revisor que reconciliou cada centavo e verificou zero vazamento de dados pessoais."*

---

## Slide 8 — Implantação em 90 Dias na SOF/MPO & Encerramento (4:35 – 5:00 · 25s)
**Roteiro Objetivo de Adoção:**
- **Dias 1–30:** Expandir de 9 para os Top 100 itens CATMAT do Elemento 30 junto à Central de Compras/MGI.
- **Dias 31–60:** Integrar o radar de crédito nunca empenhado recorrente ao ciclo da PLOA e aos relatórios bimestrais (RARDP).
- **Dias 61–90:** Piloto conjunto SOF + SEGES nos 9 órgãos prioritários da Matriz ECO-SOF.
- **Links Finais:** [GitHub ECO-SOF](https://github.com/welles-abreu/eco-sof-premio-sof) · [SIOP Dados Abertos](https://www1.siop.planejamento.gov.br/siopdoc/doku.php/acesso_publico:dados_abertos) · [Compras.gov.br](https://dadosabertos.compras.gov.br/swagger-ui/index.html) · [ENAP / Prêmio SOF](https://www.enap.gov.br)
- **Fala sugerida (25s):** *"Em 90 dias e a custo zero de licenciamento, a SOF e o MGI podem expandir o ECO-SOF para os 100 maiores itens de consumo e acoplar o radar de crédito ocioso ao ciclo bimestral da SOF — transformando dados abertos em melhor qualidade do gasto, mais espaço fiscal e zero corte nas políticas que chegam ao cidadão. Muito obrigado!"*
