# Glossário Conceitual e Dicionário de Dados — Projeto ECO-SOF

> **[← Voltar à Apresentação Executiva (5 min)](https://welles-abreu.github.io/eco-sof-premio-sof/presentation/slides_5min.html)** · **[Dashboard Interativo](https://welles-abreu.github.io/eco-sof-premio-sof/dashboard/index.html)**

Este documento explica, em linguagem clara e precisa, todos os conceitos orçamentários, estatísticos, de Inteligência Artificial, de Segurança da Informação e de LGPD utilizados no **ECO-SOF**, além de documentar integralmente o esquema de colunas das bases abertas disponibilizadas neste repositório.

---

## Parte 1 — Conceitos de Orçamento Público e Compras Governamentais

| Termo / Sigla | Explicação Clara e Fonte Oficial |
| :--- | :--- |
| **SOF** | **Secretaria de Orçamento Federal**, órgão do Ministério do Planejamento e Orçamento (MPO) responsável pela elaboração, coordenação e acompanhamento do Orçamento Geral da União. [Site oficial](https://www.gov.br/planejamento/pt-br/acesso-a-informacao/institucional/unidades/sof). |
| **SIOP** | **Sistema Integrado de Planejamento e Orçamento**, plataforma oficial do Governo Federal que consolida PPA, LDO, LOA e execução orçamentária, disponibilizando consulta pública aberta via SPARQL. [Documentação Dados Abertos SIOP](https://www1.siop.planejamento.gov.br/siopdoc/doku.php/acesso_publico:dados_abertos). |
| **LOA / PLOA** | **Lei Orçamentária Anual** (lei aprovada pelo Congresso Nacional que estima receitas e fixa despesas para o exercício) e **Projeto de Lei Orçamentária Anual** (proposta encaminhada pelo Poder Executivo). |
| **Ação 2000 (Administração da Unidade)** | Ação padronizada do orçamento federal que agrupa **despesas-meio** voltadas ao funcionamento administrativo dos órgãos (energia, água, material de expediente, limpeza, apoio operacional). Focá-la garante que intervenções de eficiência **não atinjam ações finalísticas** (como vacinas, bolsas estudantis ou benefícios sociais). |
| **GND 3 (Outras Despesas Correntes)** | Grupo de Natureza da Despesa correspondente ao **custeio** (consumo, serviços de terceiros, diárias, manutenção), distinto de Pessoal (GND 1), Juros (GND 2) e Investimentos (GND 4). |
| **Elemento de Despesa 30 (Material de Consumo)** | Classificação detalhada de execução para bens de consumo imediato (papel, café, materiais de limpeza, insumos de expediente). **Nota técnica essencial:** na LOA federal, a dotação é aprovada até o nível de Modalidade/GND, sendo o Elemento 30 detalhado apenas na fase de **execução** (Empenhado, Liquidado e Pago) — por isso `dotacao_atualizada = 0` no recorte isolado de Elemento 30 no SIOP. |
| **Unidade Orçamentária (UO)** | Órgão ou entidade à qual a LOA consigna dotações específicas (código de 5 dígitos, ex.: `26101` MEC, `30108` Polícia Federal). No ECO-SOF, `codigo_uo` (SIOP) é a chave oficial que cruza com `codigoOrgao` (Compras.gov.br). |
| **UASG** | **Unidade Administrativa de Serviços Gerais** (código de 6 dígitos): unidade compradora vinculada a um órgão/UO que realiza licitações e compras no Compras.gov.br. |
| **Dotação Atualizada (`Lei + Créditos`)** | Valor autorizado para gasto no exercício, igual à Dotação Inicial da LOA somada aos créditos adicionais (suplementares, especiais e extraordinários) menos cancelamentos. |
| **Empenhado / Liquidado / Pago** | Três estágios legais da despesa pública (Lei nº 4.320/1964): **Empenho** (reserva orçamentária prévia), **Liquidação** (verificação efetiva da entrega do bem ou serviço) e **Pagamento** (transferência financeira ao fornecedor). |
| **Empoçamento Orçamentário** | Parcela da Dotação Atualizada que permanece sem liquidação efetiva ao fim do exercício (`Lei + Créditos - Liquidado`), gerando recursos ociosos que deixaram de atender outras políticas prioritárias ou inflaram Restos a Pagar Não Processados. |
| **Spending Review (Revisão de Gastos)** | Metodologia recomendada pela OCDE e adotada pelo MPO/SOF para identificar ineficiências e abrir espaço fiscal mediante melhoria da qualidade do gasto, sem cortar resultados de governo. |
| **CATMAT** | **Catálogo de Materiais** do Governo Federal (Compras.gov.br / SEGES-MGI), que padroniza especificações técnicas de itens por código numérico único (ex.: `461889` = Papel Sulfite A4 75g Alvura Superior). |
| **SISPP vs. SISRP** | **SISPP** é a contratação tradicional/avulsa vinculada à demanda imediata da UASG; **SISRP** é o **Sistema de Registro de Preços** (Atas de Registro de Preços — ARP, Lei nº 14.133/2021), que permite compras compartilhadas com ganho de escala e adesão por outros órgãos. |

---

## Parte 2 — Conceitos de Estatística Robusta, IA Explicável e Multiagentes

| Termo | Explicação Clara |
| :--- | :--- |
| **Estratificação em 5 Chaves** | Regra anti-superestimação do ECO-SOF que compara preços **somente** dentro de grupos idênticos de `(CATMAT | Unidade de Fornecimento | Capacidade | Unidade de Medida | Ano da Compra)`. Elimina erros clássicos como misturar pacote de 500 g com 1 kg ou comparar preços de 2024 com 2026 sob inflação. |
| **Segregação de Divergência Cadastral** | Mecanismo automático que separa compras com preço fora da faixa `[0,33×; 3,0×]` da mediana do estrato homogêneo (ex.: caixa com 10 resmas cadastrada erroneamente como embalagem unitária). Esses registros são **excluídos da soma de economia** e reportados apenas como alerta de governança cadastral. |
| **Mediana, Q1, Q3 e IQR** | Estatísticas não paramétricas resistentes a valores extremos: **Mediana (P50)** divide os preços ao meio; **Q1 (P25)** e **Q3 (P75)** delimitam o intervalo interquartil (`IQR = Q3 - Q1`). A **Trava Q3 → Mediana** atua apenas sobre o quarto mais caro das compras. |
| **Modified Z-Score (MAD)** | Medida robusta de desvio baseada no Desvio Absoluto Mediano (`MAD = mediana(|x - mediana|)`), proposta por Iglewicz & Hoaglin (1993): `M = 0,6745 × (x - mediana) / MAD`. Diferente do Z-Score clássico, não é distorcida por outliers. |
| **Isolation Forest (IA Explicável)** | Algoritmo de aprendizado de máquina não supervisionado (`scikit-learn`) que isola observações anômalas em árvores aleatórias usando 3 variáveis interpretáveis (`log(preço)`, `log(quantidade)` e `preço / mediana`). No ECO-SOF, só gera alerta quando o preço excede a mediana do estrato. |
| **Arquitetura Multiagentes Especialistas** | Divisão explícita de responsabilidades entre **6 agentes autônomos e auditáveis** (Orçamento, Coleta, LGPD, Análise/IA, Visualização e Auditor/Revisor), com contratos de entrada/saída bem definidos, reduzindo risco de erro silencioso e garantindo auditoria independente. |

---

## Parte 3 — Conceitos de Segurança da Informação e LGPD

| Termo | Explicação Clara |
| :--- | :--- |
| **LAI (Lei nº 12.527/2011)** | Lei de Acesso à Informação que determina a transparência ativa de dados públicos orçamentários e de contratações. [Texto oficial](https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm). |
| **LGPD (Lei nº 13.709/2018)** | Lei Geral de Proteção de Dados Pessoais. No ECO-SOF aplicam-se especialmente o **Princípio da Necessidade/Minimização (Art. 6º, III)** e **Segurança/Privacy by Design (Art. 46)**. [Texto oficial](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm). |
| **Exposição de MEI em Dados Abertos** | Em bases de compras públicas, Microempreendedores Individuais (MEI) aparecem com o **nome civil completo de pessoa física** na razão social (ex.: `XX.XXX.XXX NOME COMPLETO`). O Agente LGPD detectou **204 registros de MEI e 1 CPF de 11 dígitos** nos dados brutos e os expurgou integralmente antes da publicação. |
| **Allowlist & Fail-Closed** | Estratégia de segurança em que **apenas** colunas explicitamente autorizadas passam para a base publicada (`allowlist`), seguida de varredura automática pós-saneamento que interrompe o pipeline (`fail-closed`) caso qualquer padrão de CPF, e-mail ou telefone seja encontrado. |
| **Hash SHA-256** | Assinatura criptográfica única gerada para cada arquivo coletado e publicado, permitindo a qualquer auditor verificar matematicamente que os dados não foram adulterados. |

---

## Parte 4 — Dicionário de Variáveis das Bases Abertas Disponibilizadas

### 4.1 `data/processed/compras_publico_saneado_lgpd.csv` (1.773 registros públicos saneados — 0 PII)
| Coluna | Tipo | Descrição |
| :--- | :--- | :--- |
| `idCompraItem` | Texto | Identificador único do item na compra federal (chave de deduplicação). |
| `idCompra` | Texto | Identificador único do processo de compra no Compras.gov.br. |
| `dataCompra` / `dataResultado` | Data (`YYYY-MM-DD`) | Datas da contratação e da homologação do resultado. |
| `modalidade` / `forma` | Inteiro / Texto | Modalidade licitatória (ex.: `6` = Pregão) e forma (`SISPP` tradicional ou `SISRP` Registro de Preços). |
| `codigoItemCatalogo` | Texto | Código oficial do item no Catálogo de Materiais (CATMAT). |
| `nomeCurtoEcoSof` / `grupoCusteioEcoSof` | Texto | Rótulo analítico curto e grupo de custeio (`Expediente`, `Copa e Cozinha`, `Higiene e Limpeza`). |
| `siglaUnidadeFornecimento` / `capacidadeUnidadeFornecimento` / `siglaUnidadeMedida` | Texto / Numérico | Especificação exata da embalagem/unidade de compra usada na estratificação homogênea. |
| `quantidade` / `precoUnitario` / `valorTotalCalculado` | Numérico (BRL) | Quantidade adquirida, preço unitário homologado e valor total (`quantidade × precoUnitario`). |
| `codigoUasg` / `nomeUasg` | Texto | Código (6 dígitos) e nome da unidade compradora (UASG). |
| `codigoOrgao` / `nomeOrgao` | Texto | Código (5 dígitos, compatível com `codigo_uo` do SIOP) e nome do órgão comprador. |
| `estado` / `municipio` / `codigoMunicipio` | Texto / Inteiro | UF, nome do município e código IBGE da unidade compradora. |
| `poder` / `esfera` | Texto | Poder (`E` = Executivo, `L` = Legislativo, `J` = Judiciário) e Esfera (`F` = Federal). |

### 4.2 `data/processed/siop_acao2000_gnd3_publico.csv` e `siop_acao2000_elem30_publico.csv`
| Coluna | Tipo | Descrição |
| :--- | :--- | :--- |
| `exercicio` | Inteiro | Ano fiscal do orçamento (`2023`, `2024`, `2025` fechados; `2026` em execução). |
| `acao` / `gnd` / `elemento` | Texto | Classificadores orçamentários (`2000`, `3`, `TODOS_GND3` ou `30`). |
| `codigo_uo` / `nome_uo` | Texto | Código (5 dígitos) e denominação oficial da Unidade Orçamentária no SIOP. |
| `projeto_lei` / `dotacao_inicial` / `lei_mais_credito` | Numérico (BRL) | Valores do PLOA, LOA Inicial e Dotação Atualizada (Lei + Créditos). |
| `empenhado` / `liquidado` / `pago` | Numérico (BRL) | Valores executados em cada estágio oficial da despesa pública. |

### 4.3 Principais Bases Analíticas em `data/outputs/`
- `compras_analisadas_anomalias.csv`: Base micro homogênea (1.422 registros) com estatísticas de estrato (`mediana_preco`, `q1_preco`, `q3_preco`, `modified_z`, `iforest_flag`, `classe_risco`) e economias calculadas (`economia_conservadora_q3`, `economia_moderada_mediana`, `economia_escala_microcompras`).
- `compras_divergencia_cadastral_segregadas.csv`: 351 registros segregados (82 por divergência cadastral de unidade/preço e 269 de estratos com `n < 8`), preservados para auditoria transparente.
- `resumo_economia_por_item_catmat.csv`, `resumo_economia_por_uf.csv`, `resumo_economia_por_orgao.csv`, `resumo_economia_por_forma_contratacao.csv`: Agregações prontas para BI e controle.
- `siop_evolucao_acao2000_gnd3.csv` e `siop_evolucao_acao2000_elem30.csv`: Séries macro anuais (2023–2026).
- `siop_empocamento_trienal_por_uo.csv`: Avaliação trienal (2023–2025) de todas as UOs da Ação 2000, com `elegivel_recalibracao`, `teto_recalibrado_seguro_brl` e `espaco_fiscal_recalibravel_brl`.
- `cruzamento_micro_macro_ecosop.csv`: Integração dos 9 órgãos com amostra robusta ($\ge 5$ compras homogêneas) e atuação simultânea na cesta micro e na Ação 2000 macro, ranqueadas pelo `indice_ecosop_prioridade` (0–100).
- `eco_sof_bases_consolidadas.xlsx`: Pasta de trabalho Excel com 8 abas organizadas para gestores orçamentários.
- `sumario_executivo_ecosop.json`: Fonte única de verdade (*single source of truth*) que alimenta gráficos, infográfico, dashboard e auditoria automática.
