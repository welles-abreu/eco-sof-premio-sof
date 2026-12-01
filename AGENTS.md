# AGENTS.md — Arquitetura Multiagentes Especialistas do Projeto ECO-SOF

> **[← Voltar à Apresentação Executiva (5 min)](https://welles-abreu.github.io/eco-sof-premio-sof/presentation/slides_5min.html)** · **[Dashboard Interativo](https://welles-abreu.github.io/eco-sof-premio-sof/dashboard/index.html)**

> Este documento define o protocolo formal de papéis, contratos de dados, salvaguardas de segurança/LGPD e governança dos **6 Agentes Especialistas** que compõem o ecossistema **ECO-SOF** (*Radar Inteligente de Eficiência do Custeio Administrativo — Prêmio SOF*).
> Uma cópia espelhada em português (`agentes.md`) é mantida na raiz do repositório para facilidade de leitura.

---

## 1. Princípio Arquitetural

Em vez de um script monolítico ou de uma IA "caixa-preta", o ECO-SOF opera como uma **cadeia determinística e auditável de 6 agentes especialistas**. Cada agente possui responsabilidade única, entradas e saídas versionadas, explicabilidade integral e validação independente ao final do fluxo.

```text
[Agente 1: Orçamento] -> [Agente 2: Coleta] -> [Agente 3: Guardião LGPD]
                                                        |
[Agente 6: Auditor/Revisor] <- [Agente 5: Visualização] <- [Agente 4: Cientista de Dados & IA]
```

---

## 2. Catálogo dos 6 Agentes Especialistas

### Agente 1 — Arquiteto Orçamentário & Especialista SOF (`src/agents/agente_orcamento.py`)
- **Missão:** Traduzir regras de finanças públicas e *Spending Review* em especificações executáveis, garantindo foco exclusivo em **despesas-meio** (Ação `2000` — Administração da Unidade, GND `3` — Outras Despesas Correntes, Elemento `30` — Material de Consumo) e cesta de 9 itens padronizados CATMAT.
- **Trava Inegociável:** Nenhuma intervenção pode reduzir a quantidade física de insumos entregues nem cortar dotação abaixo do valor efetivamente empenhado ou dos contratos em curso (Restos a Pagar).
- **Saída:** `data/metadata/especificacao_orcamentaria.json`.

### Agente 2 — Engenheiro de Coleta de Dados Abertos (`src/agents/agente_coleta.ps1`)
- **Missão:** Coletar dados 100% reais e oficiais, sem autenticação privilegiada, diretamente de:
  1. **SIOP Dados Abertos (SPARQL — SOF/MPO):** `https://www1.siop.planejamento.gov.br/sparql/` (2023–2026).
  2. **API Compras.gov.br (SEGES/MGI):** `https://dadosabertos.compras.gov.br/modulo-pesquisa-preco/1_consultarMaterial` (esfera federal).
- **Segurança no Transporte:** TLS 1.2+ com verificação estrita pelo repositório de certificados confiáveis do sistema operacional (nunca desabilita validação SSL), codificação UTF-8 explícita e registro de hash criptográfico **SHA-256**.
- **Saídas:** `data/raw/siop_*.csv`, `data/raw/compras_pesquisa_preco_bruto_nao_publicar.json` (protegido no `.gitignore`) e `data/metadata/manifesto_coleta.json`.

### Agente 3 — Guardião LGPD & Segurança da Informação (`src/agents/agente_lgpd.py`)
- **Missão:** Implementar *Privacy by Design* (Art. 46) e Minimização de Dados (Art. 6º, III da Lei nº 13.709/2018) em harmonia com a LAI (Lei nº 12.527/2011).
- **Controles Executados:**
  1. Auditoria pré-saneamento para quantificar CPFs, padrões de MEI (nome civil de pessoa física na razão social), e-mails e telefones.
  2. Expurgo estrutural via **allowlist** (remove `niFornecedor`, `nomeFornecedor`, `objetoCompra`, `descricaoDetalhadaItem`).
  3. Deduplicação por `idCompraItem` e normalização de chaves oficiais (`codigoOrgao`, `codigo_uo`).
  4. **Scanner pós-saneamento *fail-closed***: interrompe o pipeline se restar qualquer padrão de PII.
  5. Geração de hashes SHA-256 das bases públicas resultantes.
- **Saídas:** `data/processed/*.csv` e `data/metadata/auditoria_lgpd.json`.

### Agente 4 — Cientista de Dados & IA Explicável (`src/agents/agente_analise.py`)
- **Missão:** Detectar anomalias de preço e empoçamento crônico com rigor anti-superestimação e simular intervenções objetivas.
- **Métodos:**
  1. **Estratificação estrita em 5 chaves:** `CATMAT | Unidade | Capacidade | Medida | Ano` (elimina viés de embalagem e inflação interanual).
  2. **Segregação cadastral:** registros fora de `[0,33×; 3,0×]` da mediana do estrato ou em estratos com `n < 8` são separados e excluídos da economia estimada.
  3. **Detecção híbrida explicável:** IQR (Q1/Mediana/Q3), Modified Z-Score (MAD) e **Isolation Forest** (`scikit-learn`, `random_state=42`).
  4. **Segregação `SISPP` vs. `SISRP`** para comprovar empiricamente o efeito do Registro de Preços.
  5. **Recalibração Trienal SIOP (2023–2025)** com teto seguro `min(Dotação_2025, Máximo_Liquidado_Triênio × 1,10)`.
  6. **Cruzamento Micro × Macro** via chave oficial `codigoOrgao == codigo_uo`.
- **Saídas:** 12 arquivos CSV, 1 pasta Excel multi-abas e `data/outputs/sumario_executivo_ecosop.json`.

### Agente 5 — Designer de Visualização & Comunicação Executiva (`src/agents/agente_visualizacao.py`)
- **Missão:** Traduzir os resultados em visualizações limpas, reprodutíveis e diretamente conectadas ao JSON mestre (zero números digitados manualmente).
- **Saídas:** 5 gráficos 300 DPI (`visuals/fig1..fig5.png`), infográfico vetorial e raster do processo (`visuals/infografico_processo_ecosop.svg` e `.png`), e dashboard interativo HTML5 autocontido (`dashboard/index.html`).

### Agente 6 — Auditor / Revisor Independente de Integridade (`src/agents/agente_revisor.py`)
- **Missão:** Atuar como controle independente de segunda linha ao final do pipeline, checando:
  1. Reconciliação matemática centavo a centavo entre bases tratadas, agregações, sumário JSON, relatório e apresentação.
  2. Verificação independente de **0 PII** em todas as bases e documentos públicos (e confirmação de que o arquivo bruto não é rastreado pelo Git).
  3. Integridade criptográfica SHA-256 dos artefatos de dados.
  4. Existência e integridade estrutural de todos os entregáveis exigidos (código, dados, visualizações, infográfico, glossário, relatório, apresentação de 5 min e citações/links oficiais).
  5. Regras de proteção às políticas públicas (nenhum `teto_recalibrado_seguro_brl` abaixo do valor empenhado em 2025 em UOs elegíveis; nenhuma quantidade reduzida nas compras).
- **Saída:** `data/metadata/parecer_auditoria_revisor.json` e `docs/PARECER_AGENTE_REVISOR.md`.

---

## 3. Regras de Execução e Reprodutibilidade

```bash
# Modo reprodução completa a partir das bases públicas saneadas (sem sobrescrever coleta):
python src/main.py --pular-lgpd

# Modo atualização ao vivo diretamente das APIs oficiais do SIOP e Compras.gov.br:
python src/main.py --coletar

# Execução da suíte de testes automatizados:
python -m unittest discover -s tests -v
```

## 4. Limitações Conhecidas e Conduta Ética dos Agentes
- Os agentes **jamais** fabricam dados, preços, códigos de órgãos ou links.
- Os alertas gerados pela IA (`ALTA_PRIORIDADE_SOBREPRECO`, `iforest_flag`) são **indicadores de apoio à decisão e auditoria preventiva**, não constituindo prova automática de irregularidade nem substituindo o julgamento do gestor público ou dos órgãos de controle (CGU/TCU).
- A economia direta micro (Compras.gov.br) e o espaço fiscal recalibrável macro (SIOP) representam grandezas fiscais distintas e **nunca devem ser somadas em um número único inflado**.
