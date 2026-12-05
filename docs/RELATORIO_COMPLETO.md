# Relatório Técnico Completo — Projeto ECO-SOF

> **[← Voltar à Apresentação Executiva (10 min)](https://welles-abreu.github.io/eco-sof-premio-sof/presentation/slides_5min.html)** · **[Dashboard Interativo](https://welles-abreu.github.io/eco-sof-premio-sof/dashboard/index.html)** · **Status:** *Projeto em elaboração, sujeito a mudanças e aberto a críticas via [LinkedIn](https://www.linkedin.com/in/welles-abreu).*

**Radar Inteligente de Eficiência do Custeio Administrativo (Ação 2000 & Material de Consumo)**  
*Arquitetura Multiagentes Especialistas com Dados Abertos Oficiais (SIOP + Compras.gov.br), Conformidade LGPD e Intervenções Sem Prejuízo às Políticas Públicas*

---

## 1. Sumário Executivo

O **ECO-SOF** é uma solução aberta e reproduzível desenvolvida com foco na categoria **Soluções em Dados Orçamentários do Prêmio SOF** (Secretaria de Orçamento Federal — SOF/MPO e Escola Nacional de Administração Pública — ENAP). Seu objetivo é demonstrar, de forma simples, auditável e sem exageros, como a integração entre **dados abertos do orçamento federal (SIOP)** e **dados abertos de preços praticados em contratações (Compras.gov.br)**, conduzida por uma **arquitetura de 6 agentes especialistas**, identifica oportunidades concretas de economia e espaço fiscal **sem prejudicar nenhum programa finalístico ou entrega ao cidadão**.

### Principais Resultados Comprovados (Dados Reais 2023–2026)

| Eixo de Análise | Base Oficial Analisada | Achado Principal | Intervenção Objetiva (0% Corte Finalístico) |
| :--- | :--- | :--- | :--- |
| **Pilar Micro — Eficiência de Preços** | **1.422 compras federais homogêneas** (de 1.800 coletadas; 268 órgãos, 729 UASGs, 27 UFs; jul/2024–nov/2026; **R$ 101,35 mi**) | Dispersão significativa dentro do **mesmo** item, embalagem, capacidade e ano. Compras avulsas (`SISPP`) apresentam desperdício de **9,73%**, contra **2,90%** nas atas (`SISRP`) — diferença de **3,4×**. | **Trava Q3 → Mediana & Atas Centralizadas (Lei 14.133/2021):** economia direta de **R$ 4,03 mi (3,98%)** no cenário conservador e **R$ 6,51 mi (6,43%)** no moderado, preservando **100% da quantidade física**. |
| **Escalonamento Prudencial (Elem. 30)** | **R$ 289,49 mi** liquidados no Elemento 30 (Material de Consumo) da Ação 2000 em 2025 (SIOP) | Aplicando a taxa conservadora (3,98%) apenas sobre 25% a 50% do elemento (excluindo itens específicos). | Potencial prudencial de **R$ 2,88 mi** (25% de cobertura) a **R$ 5,76 mi/ano** (50% de cobertura) apenas no Elemento 30 da Ação 2000. |
| **Pilar Micro — Ganho de Escala** | Estratos homogêneos com lotes pequenos vs. consolidados | Microcompras abaixo da mediana de quantidade pagam prêmios de fragmentação de 8% a 58% em itens como água mineral, papel A4 e café. | **Consolidação Semestral por UF/Órgão:** ganho adicional de **R$ 490,85 mil (0,48%)** na cesta, complementar à Intervenção 1. |
| **Pilar Macro — Eficiência Alocativa** | **SIOP Ação 2000 / GND 3 (2023–2026):** **R$ 12,55 bi** de dotação atualizada em 2025 (110 UOs) | Empenho de **98,93%**; diferença até o pago (**R$ 2,85 bi**) refere-se a **Restos a Pagar** de contratos em curso, mas **R$ 134,37 mi** nunca foram empenhados (caducaram). **14 UOs** tiveram saldo ocioso ≥ R$ 1 mi em ≥ 2 dos 3 anos fechados (2023–2025). | **Remanejamento Tempestivo de Crédito Ocioso:** libera 90% do saldo nunca empenhado de 2025 nessas 14 UOs (**R$ 66,86 mi — 0,53%**), preservando **100% do empenhado e dos Restos a Pagar**. |
| **Segurança & LGPD** | Auditoria *Privacy by Design* sobre os 1.800 registros brutos | Identificados **204 MEIs (com nome civil de PF)** e **1 CPF** nos dados abertos brutos do Compras.gov.br. | Expurgo integral via *allowlist* + `.gitignore` + scanner *fail-closed* → **0 PII nas bases públicas**. |

> **Nota de Rigor Fiscal:** A economia financeira direta em compras (Pilar Micro) e o espaço fiscal recalibrável em dotações (Pilar Macro) possuem naturezas fiscais distintas e **não são somados entre si**, evitando dupla contagem ou inflação artificial de resultados.

---

## 2. Arquitetura Multiagentes Especialistas e Fluxo Completo

Todo o processo foi executado e documentado em uma cadeia determinística de **6 Agentes Especialistas** (especificados em [`AGENTS.md`](../AGENTS.md) e [`agentes.md`](../agentes.md)):

![Infográfico Completo do Processo Multiagentes ECO-SOF](../visuals/infografico_processo_ecosop.png)

1. **Agente 1 — Arquiteto Orçamentário (`src/agents/agente_orcamento.py`):** Seleciona exclusivamente **despesas-meio** (Ação `2000` — Administração da Unidade, GND `3` — Outras Despesas Correntes e Elemento `30` — Material de Consumo) e uma cesta padronizada de 9 códigos CATMAT de altíssimo giro administrativo, impondo a cláusula de proteção total às políticas finalísticas.
2. **Agente 2 — Engenheiro de Coleta (`src/agents/agente_coleta.ps1`):** Consulta as APIs oficiais do **SIOP SPARQL** (`https://www1.siop.planejamento.gov.br/sparql/`) e do **Compras.gov.br** (`https://dadosabertos.compras.gov.br/modulo-pesquisa-preco/1_consultarMaterial`) utilizando validação estrita TLS 1.2+ nativa do sistema operacional, codificação UTF-8 explícita e registro de hash SHA-256 em [`data/metadata/manifesto_coleta.json`](../data/metadata/manifesto_coleta.json).
3. **Agente 3 — Guardião LGPD & Segurança (`src/agents/agente_lgpd.py`):** Audita riscos de dados pessoais nos arquivos brutos, aplica minimização por *allowlist* (Art. 6º, III da LGPD), deduplica 27 registros repetidos e executa varredura *fail-closed* pós-saneamento (detalhamento em [`docs/RELATORIO_LGPD_SEGURANCA.md`](RELATORIO_LGPD_SEGURANCA.md)).
4. **Agente 4 — Cientista de Dados & IA Explicável (`src/agents/agente_analise.py`):** Aplica estratificação rigorosa em 5 chaves, estatística robusta (IQR e Modified Z-Score/MAD), aprendizado de máquina interpretável (`Isolation Forest`), diagnóstico trienal de empoçamento no SIOP e o cruzamento inédito Micro × Macro.
5. **Agente 5 — Designer de Visualização (`src/agents/agente_visualizacao.py`):** Gera 5 gráficos de alta resolução (300 DPI), o infográfico vetorial/PNG e o dashboard interativo HTML5 autocontido ([`dashboard/index.html`](../dashboard/index.html)), sempre lendo diretamente do arquivo mestre [`data/outputs/sumario_executivo_ecosop.json`](../data/outputs/sumario_executivo_ecosop.json).
6. **Agente 6 — Auditor / Revisor Independente (`src/agents/agente_revisor.py`):** Realiza conferência matemática centavo a centavo, valida 0 PII nas bases e documentos, verifica hashes SHA-256 e confirma matematicamente que nenhuma intervenção viola as travas de proteção de políticas públicas ([`docs/PARECER_AGENTE_REVISOR.md`](PARECER_AGENTE_REVISOR.md)).

---

## 3. Metodologia Explicada e Rigor Anti-Superestimação

### 3.1 Por que a Estratificação em 5 Chaves é Decisiva?
Uma armadilha frequente em análises superficiais de compras públicas é comparar preços sob o mesmo código CATMAT sem controlar tamanho de embalagem ou ano da compra. Por exemplo, no item **Café Torrado Moído Superior (`463581`)**, coexistem registros de pacotes de **500 g** e **1 kg**, além de variações de preço entre 2024 e 2026.

Para eliminar 100% desse viés, o ECO-SOF só compara compras dentro de **estratos estritamente homogêneos de 5 chaves**:
$$\text{Estrato} = (\text{CATMAT} \mid \text{Unidade de Fornecimento} \mid \text{Capacidade} \mid \text{Unidade de Medida} \mid \text{Ano da Compra})$$

Além disso:
- Estratos com menos de 8 compras (`269` registros) são segregados para evitar inferência estatística frágil.
- Registros com preço fora do intervalo `[0,33×; 3,0×]` da mediana do próprio estrato homogêneo (`82` registros) são classificados como **possível divergência cadastral/embalagem** (ex.: caixa fechada lançada como unidade) e **excluídos da estimativa de economia**, sendo exportados separadamente em [`data/outputs/compras_divergencia_cadastral_segregadas.csv`](../data/outputs/compras_divergencia_cadastral_segregadas.csv) como insumo de melhoria cadastral.

Esse rigor reduziu uma estimativa bruta ilusória de quase 20% para uma estimativa **conservadora, realista e defensável de 3,98% (Q3 → Mediana) a 6,43% (Mediana)** — perfeitamente aderente à literatura empírica da OCDE sobre eficiência em compras públicas padronizadas.

### 3.2 IA Explicável e Estatística Robusta
Cada uma das **1.422 compras homogêneas** (distribuídas em **42 estratos**) recebe três métricas totalmente transparentes:
1. **Regra Interquartil (Q1, Mediana, Q3):** identifica as **352 compras** acima do 3º quartil (o quarto mais caro do mesmo estrato).
2. **Modified Z-Score (Iglewicz & Hoaglin, 1993):** mede o afastamento em múltiplos do Desvio Absoluto Mediano (MAD), resistente a distorções extremas.
3. **Isolation Forest (`scikit-learn`, 150 árvores, `contamination=0.10`, `random_state=42`):** treinado por estrato sobre `log1p(precoUnitario)`, `log1p(quantidade)` e `razao_preco_mediana`, sinalizando **94 anomalias de sobrepreço** (sempre condicionadas a preço acima da mediana do estrato).

---

## 4. Resultados Detalhados — Pilar Micro (Compras.gov.br)

![Dispersão e Economia por Item CATMAT e Comparativo SISPP vs SISRP](../visuals/fig1_dispersao_economia_catmat.png)

### 4.1 Economia Direta por Item Padronizado CATMAT (100% da Quantidade Preservada)

| CATMAT | Item Padronizado | Grupo | Compras Homog. | Valor Homologado (R$) | Econ. Conservadora Q3 (R$) | % Q3 | Econ. Moderada Mediana (R$) | % Med. | Anomalias IForest |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `463581` | Café Torrado Moído Superior | Copa e Cozinha | 151 | 52.121.139,94 | **2.536.631,48** | 4,87% | 3.711.442,69 | 7,12% | 7 |
| `606523` | Café Torrado Moído Tipo Único | Copa e Cozinha | 157 | 16.779.159,64 | **645.462,14** | 3,85% | 1.543.422,59 | 9,20% | 10 |
| `445485` | Água Mineral Sem Gás Retornável | Copa e Cozinha | 182 | 3.827.607,13 | **230.804,84** | 6,03% | 309.765,98 | 8,09% | 10 |
| `461889` | Papel A4 75g Alvura Superior | Expediente | 169 | 9.383.773,58 | **159.363,39** | 1,70% | 267.396,92 | 2,85% | 11 |
| `419219` | Copo Descartável 200ml ABNT | Copa e Cozinha | 150 | 4.204.358,68 | **132.779,40** | 3,16% | 226.562,04 | 5,39% | 11 |
| `463996` | Açúcar Refinado Branco | Copa e Cozinha | 162 | 2.771.725,52 | **114.130,95** | 4,12% | 135.294,54 | 4,88% | 9 |
| `396196` | Desinfetante Quaternário Amônio 50% | Higiene e Limpeza | 137 | 765.251,60 | **106.081,41** | 13,86% | 140.962,25 | 18,42% | 11 |
| `461828` | Papel A4 75g pH Alcalino | Expediente | 177 | 11.312.301,96 | **101.815,09** | 0,90% | 167.786,44 | 1,48% | 13 |
| `481018` | Esponja de Limpeza Lã de Aço | Higiene e Limpeza | 137 | 181.078,94 | **6.328,49** | 3,49% | 8.877,86 | 4,90% | 12 |
| **Total** | **Cesta de 9 Itens Padronizados** | **3 Grupos** | **1.422** | **101.346.396,99** | **4.033.397,19** | **3,98%** | **6.511.511,31** | **6,43%** | **94** |

### 4.2 Evidência Empírica: Compra Tradicional (`SISPP`) vs. Registro de Preços (`SISRP`)
- **SISPP (contratação tradicional/avulsa):** 631 compras, valor total de **R$ 15.983.179,43**, economia conservadora de **R$ 1.555.386,39 (9,73%)** — demonstrando alto sobrepreço quando órgãos compram isoladamente.
- **SISRP (Atas de Registro de Preços):** 791 registros, valor registrado total de **R$ 85.363.217,56**, economia conservadora de **R$ 2.478.010,80 (2,90%)** — evidência direta de que o mecanismo de registro de preços reduz em **3,4 vezes** a ineficiência relativa de preço (lembrando que em `SISRP` o valor representa o teto registrado da ata, sujeito à taxa de utilização efetiva).

### 4.3 Efeito Escala na Consolidação de Microcompras (Intervenção 2)
Nos estratos mais frequentes de 2026, compras abaixo da mediana de quantidade pagam consistentemente mais caro do que lotes consolidados:
- **Água Mineral 20 L retornável (`445485`, 2026):** mediana de **R$ 13,25** em microcompras vs. **R$ 10,28** em lotes consolidados (**+28,95%** de prêmio de fragmentação).
- **Café Tipo Único 500 g (`606523`, 2026):** mediana de **R$ 26,00** vs. **R$ 21,47** (**+21,10%**).
- **Papel A4 75g Alvura Superior 500 fls (`461889`, 2026):** mediana de **R$ 25,00** vs. **R$ 21,88** (**+14,23%**).

A consolidação semestral de microcompras por UF/Órgão gera **R$ 490.850,27 (0,48%)** de ganho direto de escala na cesta, além de reduzir o custo processual de instruir centenas de pequenos processos repetitivos.

---

## 5. Resultados Detalhados — Pilar Macro (SIOP Ação 2000 / GND 3)

![Execução Orçamentária e Empoçamento na Ação 2000 GND 3](../visuals/fig2_siop_execucao_empocamento.png)

### 5.1 Evolução Orçamentária Oficial (2023–2026) — Ação 2000 / GND 3

| Exercício | UOs | Dotação Atualizada (Lei + Créditos) | Empenhado | Liquidado | Pago | Taxa Empenho | Taxa Liquidação | Empoçamento (`Dot. - Liq.`) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2023** (fechado) | 135 | R$ 10,72 bi | R$ 10,66 bi | R$ 7,88 bi | R$ 7,76 bi | 99,46% | 73,45% | **R$ 2,85 bi** (26,55%) |
| **2024** (fechado) | 110 | R$ 11,04 bi | R$ 11,01 bi | R$ 8,67 bi | R$ 8,41 bi | 99,72% | 78,49% | **R$ 2,38 bi** (21,51%) |
| **2025** (fechado) | 110 | **R$ 12,55 bi** | R$ 12,42 bi | **R$ 9,87 bi** | R$ 9,57 bi | **98,93%** | **78,62%** | **R$ 2,68 bi** (21,38%) |
| **2026*** (até nov/26) | 111 | R$ 14,05 bi | R$ 11,80 bi | R$ 8,83 bi | R$ 8,57 bi | 83,99% | 62,86% | R$ 5,22 bi* (em curso) |

*\*Observação metodológica: o exercício de 2026 está em andamento (coleta em 30/11/2026) e é exibido apenas para acompanhamento; a regra de recalibração utiliza exclusivamente os **três exercícios fechados consecutivos (2023, 2024 e 2025)**.*

No recorte específico do **Elemento de Despesa 30 (Material de Consumo)** na Ação 2000, a execução liquidada manteve-se estável em torno de **R$ 276 milhões a R$ 310 milhões/ano** (R$ 309,90 mi em 2023; R$ 275,96 mi em 2024; **R$ 289,49 mi em 2025**; e R$ 265,99 mi até nov/2026).

### 5.2 Intervenção 3 — Remanejamento Tempestivo de Crédito Nunca Empenhado (SIOP 2023–2025)

![Top 10 UOs com Saldo Ocioso Recorrente](../visuals/fig3_top_uos_recalibracao.png)

Um erro comum em análises orçamentárias é tratar `Dotação - Liquidado` como "sobra": na Ação 2000, quase todo o valor não liquidado no próprio ano foi **empenhado** (**98,93%** em 2025) e corresponde a **Restos a Pagar** de contratos continuados em execução. Para evitar qualquer prejuízo a contratos vigentes, o ECO-SOF isola estritamente o **saldo nunca empenhado** (`Dotação Atualizada - Empenhado`): crédito autorizado que não gerou compromisso e caducou ao final do exercício (**R$ 134,37 milhões** em 2025; média de **R$ 82,18 milhões/ano** no triênio 2023–2025).

Identificando as **14 Unidades Orçamentárias** que mantiveram saldo nunca empenhado ≥ R$ 1 milhão em pelo menos **2 dos 3 anos fechados (2023–2025)** e aplicando remanejamento de **90%** do saldo ocioso de 2025 (mantendo 10% de colchão e preservando **100% do empenhado**), obtêm-se **R$ 66.857.144,40 (R$ 66,86 milhões — 0,53% da dotação 2025)** realocáveis antes do fim do exercício:

| UO | Unidade Orçamentária | Dotação 2025 (R$) | Saldo Ocioso 2023 (R$) | Saldo Ocioso 2024 (R$) | Saldo Ocioso 2025 (R$) | Anos ≥ R$ 1 mi | Remanejável 90% (R$) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `39252` | DNIT | 315.765.664,00 | 173.320,00 | 1.157.887,00 | 16.556.737,00 | 2 / 3 | **14.901.063,30** |
| `56101` | Min. das Cidades — Adm. Direta | 105.101.924,00 | 4.353.304,00 | 1.622.648,00 | 15.726.352,00 | 3 / 3 | **14.153.716,80** |
| `35101` | Min. Relações Exteriores — Adm. Direta | 395.239.571,00 | 4.581.531,00 | 1.855,00 | 15.374.956,00 | 2 / 3 | **13.837.460,40** |
| `41231` | ANATEL | 159.788.289,00 | 1.628.886,00 | 1.529.067,00 | 8.605.557,00 | 3 / 3 | **7.745.001,30** |
| `28202` | INMETRO | 149.969.017,00 | 3.744,00 | 4.685.647,00 | 7.391.979,00 | 2 / 3 | **6.652.781,10** |
| `26298` | FNDE | 153.382.497,00 | 1.682.138,00 | 3.757.589,00 | 3.504.838,00 | 3 / 3 | **3.154.354,20** |
| `36212` | ANVISA | 115.637.392,00 | 561.716,00 | 1.321.114,00 | 3.421.830,00 | 2 / 3 | **3.079.647,00** |
| `32101` | Min. Minas e Energia — Adm. Direta | 42.196.494,00 | 64.960,00 | 2.273.504,00 | 1.266.995,00 | 2 / 3 | **1.140.295,50** |
| `53203` | SUDENE | 22.878.887,00 | 1.519.222,00 | 57.624,00 | 1.237.728,00 | 2 / 3 | **1.113.955,20** |
| `55101` | Min. Desenv. e Assistência Social | 41.213.733,00 | 1.539.770,00 | 1.918.234,00 | 429.030,00 | 2 / 3 | **386.127,00** |
| **Total (14 UOs)** | **Todas as 14 UOs elegíveis** | — | — | — | **74.285.716,00** | **≥ 2 / 3** | **66.857.144,40** |

---

## 6. Inovação Central — Matriz Estratégica Micro × Macro (9 Órgãos com ≥ 5 Compras)

![Matriz Estratégica Inédita ECO-SOF Micro x Macro](../visuals/fig4_matriz_ecosop_micro_macro.png)

O cruzamento direto via chave `codigoOrgao` (Compras.gov.br) = `codigo_uo` (SIOP), filtrado para órgãos com **amostra mínima de 5 compras homogêneas na cesta** (eliminando ruído de $n=1$), permite à SOF e à SEGES/MGI aplicarem **intervenções cirúrgicas por quadrante**:
- **Quadrante 4 — Ação Integrada (Polícia Federal `30108`, IMBEL `52221`, Comando do Exército `52121`):** combinam potencial de economia em compras com baixa liquidação no próprio ano. Na **Polícia Federal (`30108`, $n=18$)**, há **R$ 703,50 mil (25,35%)** de economia conservadora na cesta; no **Comando do Exército (`52121`, $n=257$)**, **R$ 1,92 milhão (4,78%)**; e na **IMBEL (`52221`, $n=17$)**, **R$ 19,02 mil (11,52%)**.
- **Quadrante 3 — Foco Macro (EMBRAPA `22202`, Aeronáutica `52111`, EBSERH `26443`):** preços micro competitivos (0,43% a 2,46% de desvio), porém baixa liquidação dentro do próprio exercício — foco em cronograma de empenho e gestão de Restos a Pagar.
- **Quadrante 1 — Benchmark (Comando da Marinha `52131`, Presidência da República `20101`, FIOCRUZ `36201`):** alta eficiência simultânea (liquidação > 88% e desvio micro ≤ 0,52%).

![Síntese das Intervenções ECO-SOF](../visuals/fig5_sintese_intervencoes_economia.png)

---

## 7. Replicabilidade do Modelo e Potencial de Expansão para Outros Tipos de Gastos

Além de demonstrar economia imediata na cesta piloto do Elemento `30`, a arquitetura multiagentes do **ECO-SOF** funciona como um **modelo de referência replicável** para qualquer despesa contratável da Administração Pública: basta substituir o código de catálogo (`1_consultarMaterial` → `3_consultarServico` para CATSER, ou API do PNCP para estados e municípios) e apontar o recorte do SIOP.

![Replicabilidade e Expansão ECO-SOF para Outros Gastos](../visuals/fig6_expansao_replicabilidade.png)

A partir de consulta oficial direta ao **SIOP 2025** ([`siop_2025_elementos_expansao_publico.csv`](../data/processed/siop_2025_elementos_expansao_publico.csv)), avaliamos a expansão para os **5 grandes elementos contratáveis do GND 3** com parâmetros conservadores diferenciados por natureza de despesa (preservando integralmente quantidades físicas, níveis de serviço e pisos salariais/CCT):

| Escopo / Elemento (SIOP 2025) | Liquidado 2025 | Módulo Compras.gov.br | Cob. / Taxa Conservadora | Economia Conservadora / Ano | Economia Moderada / Ano |
| :--- | :---: | :--- | :---: | :---: | :---: |
| **Onda 1 — Ação 2000 (Despesa-Meio): El. `39` Serviços PJ** | R$ 3,32 bi | `CATSER (3_consultarServico)` | 20% × 2,0% | **R$ 13,28 mi** | R$ 34,85 mi |
| **Onda 1 — Ação 2000: El. `40` Serviços de TIC** | R$ 1,58 bi | `CATSER / SGD-MGI` | 20% × 2,0% | **R$ 6,32 mi** | R$ 16,59 mi |
| **Onda 1 — Ação 2000: El. `37` Locação de Mão de Obra** | R$ 3,24 bi | `CATSER (BDI/taxa adm.)` | 15% × 1,0% | **R$ 4,87 mi** | R$ 12,17 mi |
| **Onda 1 — Ação 2000: El. `30` Material de Consumo (piloto)** | R$ 289,49 mi | `CATMAT (1_consultarMaterial)` | 25% × 3,98% | **R$ 2,88 mi** | R$ 5,76 mi |
| **Onda 1 — Ação 2000: El. `33` Passagens e Locomoção** | R$ 412,18 mi | `CATSER / SCDP` | 20% × 2,0% | **R$ 1,65 mi** | R$ 4,33 mi |
| **Subtotal Onda 1 (Ação 2000 — 5 Elementos)** | **R$ 8,84 bi** | **CATMAT + CATSER** | — | **R$ 28,99 mi/ano** | **R$ 73,69 mi/ano** |
| **Onda 2 — Universo Federal GND 3 (Outras Ações, 5 Elem.)** | **R$ 84,43 bi** | **CATMAT + CATSER** | **15%–25% × 1,0%–3,98%** | **R$ 471,51 mi/ano** | **R$ 1,06 bi/ano** |

Esses resultados evidenciam que o **ECO-SOF** não é apenas uma análise isolada de insumos de escritório, mas um **padrão metodológico escalável** para políticas de *Spending Review* na União, Estados e Municípios (via PNCP).

---

## 8. Limitações Metodológicas e Transparência Científica

1. **Amostra Micro vs. Universo Completo:** Foram coletadas até 200 compras mais recentes por item da cesta de 9 CATMATs (1.800 registros brutos, 1.422 homogêneos). Em implantação operacional na SOF/MGI, o mesmo script pode coletar os Top 100 itens CATMAT do Elemento 30.
2. **Valor Registrado em `SISRP`:** Nas Atas de Registro de Preços (`SISRP`), a quantidade representa o teto registrado e não necessariamente o empenho integral imediato; por isso reportamos separadamente `SISPP` (R$ 1,56 mi / 9,73%) e `SISRP` (R$ 2,48 mi / 2,90%).
3. **Diferenças Logísticas Regionais:** O custo de frete em regiões remotas (ex.: Amazônia Legal) pode justificar parte da dispersão de preços; por isso o ECO-SOF trata desvios acima de Q3 como **gatilho de justificativa técnica ou adesão a ARP regional**, nunca como penalização automática.
4. **Distinção Contábil entre Restos a Pagar e Crédito Ocioso no SIOP:** Os R$ 2,85 bilhões empenhados e não pagos em 2025 referem-se a obrigações em curso inscritas em Restos a Pagar; por isso a Intervenção 3 nunca os trata como sobra, atuando exclusivamente sobre o **saldo nunca empenhado** recorrente (≥ R$ 1 mi em ≥ 2 dos 3 anos fechados) e preservando 100% do empenhado + 10% do saldo.

---

## 9. Fontes Oficiais e Referências com Links

1. **SIOP — Sistema Integrado de Planejamento e Orçamento (Endpoint SPARQL Oficial — SOF/MPO):** [https://www1.siop.planejamento.gov.br/sparql/](https://www1.siop.planejamento.gov.br/sparql/)
2. **Manuais de Dados Abertos do SIOP (SOF/MPO):** [https://www1.siop.planejamento.gov.br/siopdoc/doku.php/acesso_publico:dados_abertos](https://www1.siop.planejamento.gov.br/siopdoc/doku.php/acesso_publico:dados_abertos)
3. **API de Dados Abertos Compras.gov.br (Swagger Oficial — SEGES/MGI):** [https://dadosabertos.compras.gov.br/swagger-ui/index.html](https://dadosabertos.compras.gov.br/swagger-ui/index.html)
4. **Endpoint Pesquisa de Preço de Materiais (Compras.gov.br):** [https://dadosabertos.compras.gov.br/modulo-pesquisa-preco/1_consultarMaterial](https://dadosabertos.compras.gov.br/modulo-pesquisa-preco/1_consultarMaterial)
5. **Nova Lei de Licitações e Contratos Administrativos (Lei nº 14.133/2021):** [https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm)
6. **Lei Geral de Proteção de Dados Pessoais — LGPD (Lei nº 13.709/2018):** [https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm)
7. **Lei de Acesso à Informação — LAI (Lei nº 12.527/2011):** [https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm](https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm)
8. **Lei de Finanças Públicas (Lei nº 4.320/1964):** [https://www.planalto.gov.br/ccivil_03/leis/l4320.htm](https://www.planalto.gov.br/ccivil_03/leis/l4320.htm)
9. **Prêmio SOF — ENAP / Secretaria de Orçamento Federal:** [https://www.enap.gov.br](https://www.enap.gov.br) | [https://www.gov.br/planejamento/pt-br/acesso-a-informacao/institucional/unidades/sof](https://www.gov.br/planejamento/pt-br/acesso-a-informacao/institucional/unidades/sof)
10. **Iglewicz, B., & Hoaglin, D. C. (1993).** *How to Detect and Handle Outliers*. ASQC Basic References in Quality Control, Vol. 16 (base metodológica do Modified Z-Score / MAD).
11. **Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008).** *Isolation Forest*. IEEE International Conference on Data Mining (ICDM), pp. 413–422.
