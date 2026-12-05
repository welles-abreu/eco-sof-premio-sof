# Proposta de Projeto — Prêmio SOF (Categoria: Soluções em Dados Orçamentários)

> **[← Voltar à Apresentação Executiva (10 min)](https://welles-abreu.github.io/eco-sof-premio-sof/presentation/slides_5min.html)** · **[Dashboard Interativo](https://welles-abreu.github.io/eco-sof-premio-sof/dashboard/index.html)** · **Status:** *Projeto em elaboração, sujeito a mudanças e aberto a críticas via [LinkedIn](https://www.linkedin.com/in/welles-abreu).*

**Título:** **ECO-SOF — Radar Inteligente de Eficiência do Custeio Administrativo (Ação 2000 & Material de Consumo)**  
**Subtítulo:** *Arquitetura Multiagentes Especialistas Integrando Dados Abertos do SIOP e do Compras.gov.br para Gerar Economia e Espaço Fiscal Sem Prejuízo às Políticas Públicas*  
**Alinhamento Institucional:** Secretaria de Orçamento Federal (SOF/MPO) & Escola Nacional de Administração Pública (ENAP) — Tema Central: *Revisão de Gastos (Spending Review), Qualidade do Gasto Público e Uso Responsável de IA em Dados Orçamentários*.

---

## 1. Problema Público e Relevância

No debate fiscal brasileiro, esforços de ajuste frequentemente recaem sobre cortes lineares (*across-the-board*) que atingem políticas finalísticas essenciais (saúde, educação, assistência e investimentos). Paralelamente, persistem duas ineficiências silenciosas e mensuráveis no **custeio administrativo** (despesa-meio, concentrada na **Ação 2000 — Administração da Unidade**, GND 3):

1. **Na ponta da execução (Dimensão Micro — Compras.gov.br):** Unidades federais distintas pagam preços muito dispersos por exatamente o **mesmo bem padronizado (mesmo código CATMAT, mesma embalagem, mesma capacidade e no mesmo ano)**, especialmente quando compram de forma avulsa (`SISPP`) em vez de aderirem a Atas de Registro de Preços compartilhadas (`SISRP`).
2. **Na programação orçamentária (Dimensão Macro — SIOP):** Embora a Ação 2000 empenhe **98,93%** dos **R$ 12,55 bilhões** (2025), a diferença entre empenhado e liquidado (**R$ 2,85 bi**) reflete contratos continuados em **Restos a Pagar** — e **não** deve ser confundida com sobra orçamentária. Já o **saldo nunca empenhado** (**R$ 134,37 milhões** em 2025; média de **R$ 82,18 mi/ano** no triênio 2023–2025) é crédito autorizado que caducou sem uso e poderia ter sido remanejado tempestivamente.

Até hoje, esses dois mundos — o **orçamento (SIOP)** e o **preço pago na compra (Compras.gov.br)** — são monitorados de forma fragmentada.

---

## 2. Ineditismo da Solução

Enquanto soluções premiadas anteriormente no Prêmio SOF focaram em chatbots explicativos (*Lumi-A*, *Fale com o Orçamento*), fundos temáticos (*Fundeb Fácil*, *MIRA-CFEM*) ou apoio a emendas (*ALICE*), o **ECO-SOF** inaugura uma abordagem inédita em quatro frentes:

1. **Cruzamento oficial Micro × Macro via chave `codigoOrgao` (Compras.gov.br) = `codigo_uo` (SIOP):** constrói a **Matriz Estratégica ECO-SOF 2×2**, distinguindo exatamente quais órgãos precisam de *intervenção de preço* (atas centralizadas), quais precisam de *recalibração orçamentária* (empoçamento crônico) e quais demandam *ação integrada SOF + SEGES/MGI*.
2. **Estratificação rigorosa anti-superestimação (5 chaves + segregação cadastral):** evita o erro comum de comparar caixas com unidades ou anos sob inflação, segregando automaticamente registros fora de `[0,33×; 3,0×]` da mediana para produzir estimativas conservadoras e auditáveis.
3. **Arquitetura Multiagentes Especialistas com Agente Guardião LGPD e Agente Revisor Independente:** evidencia na prática a exposição de **204 MEIs (com nome civil de pessoa física)** e **1 CPF** nos dados abertos brutos de compras, aplicando *Privacy by Design* antes da disponibilização pública.
4. **Cláusula Pétrea de Proteção aos Resultados de Governo:** todas as intervenções preservam **100% das quantidades físicas adquiridas** e **100% do pico histórico de execução liquidada + 10% de margem de segurança**.

---

## 3. Intervenções Objetivas, Simples e Economias Estimadas (Dados Reais 2023–2026)

| Intervenção | Regra Objetiva e Simples | Garantia de Proteção às Políticas | Economia / Espaço Fiscal Estimado |
| :--- | :--- | :--- | :--- |
| **1. Trava Interquartil (Q3 → Mediana) e Adesão a Atas Centralizadas** (Lei nº 14.133/2021) | Exigir justificativa técnica ou adesão automática a ARP Central (MGI) sempre que o preço estimado/homologado exceder Q3 do estrato homogêneo (mesmo CATMAT/unidade/capacidade/ano). | **100% da quantidade física entregue é mantida.** | **Cesta real (9 itens, R$ 101,35 mi):** **R$ 4,03 mi (3,98%)** no cenário conservador e **R$ 6,51 mi (6,43%)** no moderado. Em compras avulsas (`SISPP`), o potencial chega a **9,73%** (3,4× superior ao `SISRP`, 2,90%). **Escalonamento prudencial no Elem. 30 (Ação 2000, R$ 289,49 mi):** **R$ 2,88 mi** (cobertura 25%) a **R$ 5,76 mi/ano** (cobertura 50%). |
| **2. Consolidação Semestral de Microcompras por UF/Órgão** | Agrupar compras abaixo da mediana de quantidade em duas janelas anuais de Registro de Preços compartilhado por UF. | **100% da demanda das UASGs atendida**, reduzindo ainda o custo administrativo de pregões repetitivos. | **R$ 490,85 mil (0,48%)** de ganho direto adicional de escala na cesta analisada (complementar à Intervenção 1, sem dupla contagem). |
| **3. Remanejamento Tempestivo de Crédito Nunca Empenhado na Ação 2000 / GND 3** | Para UOs com saldo nunca empenhado (`Dotação Atualizada - Empenhado`) ≥ R$ 1 mi em pelo menos **2 dos 3 anos fechados (2023–2025)**, remanejar até 90% do saldo ocioso antes do encerramento do exercício (excluindo Restos a Pagar). | **Preserva 100% do valor empenhado e dos contratos em curso (+ 10% do saldo como colchão).** Atua apenas sobre crédito que caducaria sem uso. | **R$ 66,86 milhões (0,53% da dotação 2025 da Ação 2000/GND 3)** em **14 UOs** (de R$ 134,37 mi totais nunca empenhados em 2025) — espaço realocável para prioridades sem prejudicar nenhum órgão. |

*(Nota metodológica de rigor fiscal: a economia financeira direta de preços e o espaço fiscal recalibrável de dotação não são somados em um total único, pois possuem naturezas contábeis distintas.)*

---

## 4. Replicabilidade como Modelo Nacional e Potencial de Expansão (Outros Tipos de Gastos)

Mais do que um estudo pontual de 9 itens de consumo, o **ECO-SOF** foi projetado como um **modelo replicável** para qualquer despesa pública padronizável via CATMAT/CATSER (Compras.gov.br ou PNCP) combinada com o SIOP. Utilizando os valores reais liquidados no **SIOP 2025** para os 5 maiores elementos contratáveis do **GND 3 (Custeio)** — mantendo **100% das quantidades físicas, dos serviços entregues e dos pisos salariais (CCT)** — estimamos duas ondas prudentes de expansão:

| Onda de Expansão (Base SIOP 2025) | Escopo & Elementos Contratáveis | Base Liquidada 2025 | Economia Conservadora / Ano | Economia Moderada / Ano |
| :--- | :--- | :---: | :---: | :---: |
| **Onda 1 (90 dias — Ação 2000)** | 5 elementos da Ação 2000: Serviços PJ (`39`), Locação Mão de Obra (`37`), TIC (`40`), Passagens (`33`) e Material de Consumo (`30`). | **R$ 8,84 bilhões** | **R$ 28,99 milhões** | **R$ 73,69 milhões** |
| **Onda 2 (6–12 meses — Universo GND 3 Federal)** | Replicação do mesmo algoritmo (CATMAT + CATSER + SIOP) para todas as demais ações orçamentárias do GND 3. | **R$ 84,43 bilhões** | **R$ 471,51 milhões** | **R$ 1,06 bilhão** |

*Parâmetros prudentes adotados (disponíveis em [`simulacao_expansao_replicabilidade.csv`](../data/outputs/simulacao_expansao_replicabilidade.csv)):* El. `30` usa a taxa empírica observada no ECO-SOF (`3,98%`, cobertura `25%–50%`); El. `33`, `39` e `40` usam `2,0%–3,0%` (`CATSER`, cobertura `20%–35%`); e El. `37` (Mão de Obra) usa apenas `1,0%–1,5%` sobre `15%–25%` (atuando sobre BDI/taxa administrativa acima de Q3, sem afetar salários).

---

## 5. Viabilidade de Implantação na SOF/MPO (Baixo Custo e Rápida Entrega)

- **Custo de licenciamento:** **R$ 0,00** (100% código aberto em Python/PowerShell/HTML5, sem dependência de licenças proprietárias ou APIs pagas de LLMs em produção).
- **Integração institucional direta:** consome os próprios serviços oficiais já mantidos pelo MPO (**SIOP SPARQL**) e pelo MGI (**API Compras.gov.br**).
- **Cronograma sugerido de adoção (90 dias):**
  - *Dias 1–30:* Expansão da cesta de 9 para os Top 100 itens CATMAT de Material de Consumo (Elemento 30) da Central de Compras/MGI.
  - *Dias 31–60:* Integração do painel de Crédito Nunca Empenhado Recorrente às janelas bimestrais de avaliação (RARDP) e remanejamento pela SOF.
  - *Dias 61–90:* Piloto assistido nos 9 órgãos prioritários da Matriz ECO-SOF com ≥ 5 compras homogêneas (ação conjunta SOF/MPO + SEGES/MGI), com monitoramento aberto em painel público.

---

## 6. Aderência aos Critérios de Avaliação do Prêmio SOF (ENAP/SOF)

1. **Relevância e Originalidade:** Endereça diretamente a agenda prioritária de *Spending Review* da SOF com o cruzamento inédito SIOP × Compras.gov.br.
2. **Rigor Metodológico e Técnico:** Estratificação em 5 chaves, segregação de divergências cadastrais, estatística robusta (IQR/MAD) + IA explicável (`Isolation Forest`), testes automatizados e auditoria independente.
3. **Aplicabilidade Prática:** Ferramenta funcional pronta para uso, com dashboard offline/web, bases abertas CSV/Excel, scripts reprodutíveis e recomendações diretamente executáveis sob a Lei nº 14.133/2021 e o ciclo da PLOA.
4. **Transparência, Segurança e LGPD:** Conformidade comprovada com LAI e LGPD (*Privacy by Design*), hashes SHA-256 e código aberto público no GitHub.
