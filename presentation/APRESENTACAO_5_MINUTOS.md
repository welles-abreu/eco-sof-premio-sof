# Roteiro da Apresentação Executiva (Prêmio SOF)

> **⚠ Projeto em Elaboração:** Este projeto encontra-se em desenvolvimento e sujeito a alterações, com a finalidade de receber críticas e sugestões de melhoria via **[LinkedIn (Welles Matias de Abreu)](https://www.linkedin.com/in/welles-abreu)**.

**Projeto:** **ECO-SOF — Radar Inteligente de Eficiência do Custeio Administrativo**  
**Deck Web (10 min · 12 Slides):** https://welles-abreu.github.io/eco-sof-premio-sof/presentation/slides_5min.html  
**Vídeo Tutorial Narrado:** https://welles-abreu.github.io/eco-sof-premio-sof/presentation/video_tutorial.html  
**Repositório GitHub (Código, Dados, Dashboard e Relatórios):** https://github.com/welles-abreu/eco-sof-premio-sof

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

## Slide 7 — Modelo Replicável & Expansão para Outros Tipos de Gastos (3:55 – 4:30 · 35s)
**Visual:** Gráfico 6 ([`fig6_expansao_replicabilidade.png`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/visuals/fig6_expansao_replicabilidade.png))
- **O ECO-SOF como padrão metodológico nacional** (União via CATMAT/CATSER + SIOP; Estados e Municípios via PNCP):
  - **Onda 1 — Ação 2000 (5 Elementos Contratáveis = R$ 8,84 bi liquidados em 2025):** Serviços PJ (`39`), TIC (`40`), Locação de Mão de Obra (`37`), Material de Consumo (`30`) e Passagens (`33`) → **R$ 28,99 mi a R$ 73,69 mi/ano**.
  - **Onda 2 — Universo Federal GND 3 (Outras Ações = R$ 84,43 bi em 2025):** replicando os mesmos filtros prudentes (preservando entregas e pisos CCT) → **R$ 471,51 mi a R$ 1,06 bi/ano**.
- **Base de simulação aberta:** [`simulacao_expansao_replicabilidade.csv`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/data/outputs/simulacao_expansao_replicabilidade.csv)
- **Fala sugerida (35s):** *"Mais que um estudo de 9 insumos, o ECO-SOF é um modelo replicável. Aplicando exatamente a mesma lógica aos cinco maiores elementos contratáveis do custeio federal no SIOP 2025 — Serviços PJ, TIC, Passagens, Consumo e Mão de Obra — estimamos R$ 29 a R$ 73,7 milhões/ano só na Ação 2000, e de R$ 471 milhões a R$ 1,06 bilhão/ano replicando para todo o GND 3 sem cortar uma entrega ou piso salarial."*

---

## Slide 8 — Todos os Entregáveis Públicos no GitHub & Implantação em 90 Dias (4:30 – 5:00 · 30s)
**Acesso Público Completo — Todos os Produtos Disponíveis no GitHub (`welles-abreu/eco-sof-premio-sof`):**
- **Repositório Principal:** https://github.com/welles-abreu/eco-sof-premio-sof
- **Programa & Agentes:** [`src/main.py`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/src/main.py) · [`AGENTS.md`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/AGENTS.md) · [`agentes.md`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/agentes.md) · [`tests/test_ecosop.py`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/tests/test_ecosop.py)
- **Proposta, Relatório & Glossário:** [`PROPOSTA_PREMIO_SOF.md`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/docs/PROPOSTA_PREMIO_SOF.md) · [`RELATORIO_COMPLETO.md`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/docs/RELATORIO_COMPLETO.md) · [`GLOSSARIO_DE_DADOS.md`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/docs/GLOSSARIO_DE_DADOS.md)
- **Segurança/LGPD & Parecer Revisor:** [`RELATORIO_LGPD_SEGURANCA.md`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/docs/RELATORIO_LGPD_SEGURANCA.md) · [`PARECER_AGENTE_REVISOR.md`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/docs/PARECER_AGENTE_REVISOR.md)
- **Bases Abertas (0 PII):** [`data/processed/`](https://github.com/welles-abreu/eco-sof-premio-sof/tree/main/data/processed) · [`data/outputs/`](https://github.com/welles-abreu/eco-sof-premio-sof/tree/main/data/outputs) · [`eco_sof_bases_consolidadas.xlsx`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/data/outputs/eco_sof_bases_consolidadas.xlsx)
- **Dashboard, Infográfico & Slides:** [`dashboard/index.html`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/dashboard/index.html) ([Dashboard GitHub Pages](https://welles-abreu.github.io/eco-sof-premio-sof/dashboard/index.html)) · [`infografico_processo_ecosop.png`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/visuals/infografico_processo_ecosop.png) · [`slides_5min.html`](https://github.com/welles-abreu/eco-sof-premio-sof/blob/main/presentation/slides_5min.html) ([Apresentação GitHub Pages](https://welles-abreu.github.io/eco-sof-premio-sof/presentation/slides_5min.html))
- **Roteiro 90 dias (custo zero de licença):** Dias 1–30 (Top 100 CATMAT + CATSER) → Dias 31–60 (Radar de crédito ocioso na RARDP/PLOA) → Dias 61–90 (Piloto SOF + MGI nos 9 órgãos prioritários).
- **Fala sugerida (30s):** *"Todos os produtos — código multiagentes, bases saneadas com zero dados pessoais, dashboard interativo, infográfico, glossário, relatório e parecer do Agente Revisor — estão públicos e clicáveis no GitHub. Em 90 dias e a custo zero de licença, a SOF pode transformar o ECO-SOF em padrão permanente de eficiência do gasto público. Muito obrigado!"*
