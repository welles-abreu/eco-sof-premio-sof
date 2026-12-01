# agentes.md — Arquitetura Multiagentes Especialistas (Projeto ECO-SOF)

> **[← Voltar à Apresentação Executiva (5 min)](https://welles-abreu.github.io/eco-sof-premio-sof/presentation/slides_5min.html)** · **[Dashboard Interativo](https://welles-abreu.github.io/eco-sof-premio-sof/dashboard/index.html)**

> Este arquivo (`agentes.md`) documenta em português a arquitetura de **6 Agentes Especialistas** do projeto **ECO-SOF**, espelhando a especificação técnica em [`AGENTS.md`](AGENTS.md).

## Visão Geral do Fluxo Multiagentes

O ECO-SOF separa cada responsabilidade crítica em um agente especialista com escopo fechado, contratos de entrada/saída auditáveis e validação independente ao final:

| # | Agente | Arquivo | Papel Principal | Saída Verificável |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Arquiteto Orçamentário (SOF)** | [`src/agents/agente_orcamento.py`](src/agents/agente_orcamento.py) | Define o recorte de despesa-meio (Ação 2000, GND 3, Elemento 30), a cesta de 9 CATMATs e as travas de proteção aos programas finalísticos. | `data/metadata/especificacao_orcamentaria.json` |
| **2** | **Engenheiro de Coleta Aberta** | [`src/agents/agente_coleta.ps1`](src/agents/agente_coleta.ps1) | Consulta as APIs oficiais SIOP SPARQL (2023–2026) e Compras.gov.br (esfera federal) com TLS 1.2+ nativo, UTF-8 explícito e hash SHA-256. | `data/raw/*` + `data/metadata/manifesto_coleta.json` |
| **3** | **Guardião LGPD & Segurança** | [`src/agents/agente_lgpd.py`](src/agents/agente_lgpd.py) | Detecta PII/MEI/CPF nos dados brutos, aplica minimização por *allowlist*, executa scanner pós-saneamento *fail-closed* e bloqueia brutos via `.gitignore`. | `data/processed/*.csv` + `data/metadata/auditoria_lgpd.json` |
| **4** | **Cientista de Dados & IA Explicável** | [`src/agents/agente_analise.py`](src/agents/agente_analise.py) | Executa estratificação em 5 chaves, segregação de divergências cadastrais, IQR/MAD + Isolation Forest, empoçamento trienal SIOP e cruzamento Micro × Macro. | `data/outputs/*.csv`, `.xlsx`, `sumario_executivo_ecosop.json` |
| **5** | **Designer de Visualização** | [`src/agents/agente_visualizacao.py`](src/agents/agente_visualizacao.py) | Produz 5 gráficos 300 DPI, infográfico completo (SVG + PNG) e dashboard HTML5 interativo diretamente do JSON mestre. | `visuals/*` + `dashboard/index.html` |
| **6** | **Auditor / Revisor Independente** | [`src/agents/agente_revisor.py`](src/agents/agente_revisor.py) | Reconcilia valores matemáticos, valida 0 PII nas bases e documentos, verifica hashes SHA-256, checa travas de proteção de políticas e emite parecer final. | `data/metadata/parecer_auditoria_revisor.json` + `docs/PARECER_AGENTE_REVISOR.md` |

## Princípios de Governança e Integridade
1. **Explicabilidade obrigatória:** nenhuma decisão depende de modelo caixa-preta; cada alerta traz a mediana do estrato, Q3, Modified Z-Score e score do Isolation Forest.
2. **Privacidade desde a concepção (*Privacy by Design*):** o arquivo bruto com razão social de fornecedores (onde aparecem 204 MEIs com nome civil e 1 CPF) nunca é versionado nem publicado.
3. **Proteção integral das políticas públicas:** o Agente 6 reprova automaticamente o pipeline caso qualquer intervenção reduza quantidades físicas ou defina teto orçamentário abaixo do valor efetivamente empenhado em UOs elegíveis.
4. **Rastreabilidade de fontes:** todos os dados derivam exclusivamente das APIs oficiais do SIOP (`www1.siop.planejamento.gov.br/sparql/`) e do Compras.gov.br (`dadosabertos.compras.gov.br`).

Consulte o detalhamento técnico completo em [`AGENTS.md`](AGENTS.md) e o parecer emitido pelo Agente Revisor em [`docs/PARECER_AGENTE_REVISOR.md`](docs/PARECER_AGENTE_REVISOR.md).
