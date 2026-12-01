<#
.SYNOPSIS
    ECO-SOF — Agente 2: Engenheiro de Coleta de Dados Abertos (Coletor Oficial TLS-Nativo)
.DESCRIPTION
    Coleta dados abertos 100% oficiais e verificáveis de duas fontes governamentais:
    1) SIOP Dados Abertos (Endpoint SPARQL oficial do Ministério do Planejamento e Orçamento / SOF):
       Execução orçamentária da Ação 2000 (Administração da Unidade), GND 3 (Outras Despesas Correntes)
       e recorte do Elemento 30 (Material de Consumo), por Unidade Orçamentária (UO), anos 2023-2026.
    2) Compras.gov.br Dados Abertos (API Pesquisa de Preços - Módulo 1_consultarMaterial):
       Preços praticados em compras federais (esfera=F) para cesta padronizada de 9 itens CATMAT
       de custeio administrativo (expediente, copa/cozinha e higiene/limpeza).

    Usa o repositório de certificados TLS nativo do Windows (sem jamais desabilitar verificação SSL),
    gera metadados completos de proveniência e hash SHA-256 de cada arquivo bruto salvo em data/raw/.
#>

param(
    [string]$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path,
    [int]$MaxPagesPerItem = 4,
    [int]$PageSize = 50
)

$ErrorActionPreference = "Stop"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$RawDir = Join-Path $ProjectRoot "data\raw"
$MetaDir = Join-Path $ProjectRoot "data\metadata"
New-Item -ItemType Directory -Force -Path $RawDir | Out-Null
New-Item -ItemType Directory -Force -Path $MetaDir | Out-Null

$Manifest = @{
    agente = "agente_coleta"
    timestamp_utc = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
    timestamp_local = (Get-Date).ToString("yyyy-MM-ddTHH:mm:ssK")
    fontes = @()
    arquivos = @()
}

function Save-Utf8Json {
    param([string]$Path, $Object)
    $json = $Object | ConvertTo-Json -Depth 10
    [System.IO.File]::WriteAllText($Path, $json, (New-Object System.Text.UTF8Encoding($false)))
    $hash = (Get-FileHash -Path $Path -Algorithm SHA256).Hash
    return $hash
}

function Save-Utf8Csv {
    param([string]$Path, [array]$Rows)
    $csvLines = $Rows | ConvertTo-Csv -NoTypeInformation
    [System.IO.File]::WriteAllLines($Path, $csvLines, (New-Object System.Text.UTF8Encoding($false)))
    $hash = (Get-FileHash -Path $Path -Algorithm SHA256).Hash
    return $hash
}

function Invoke-SparqlUtf8 {
    param([string]$Endpoint, [string]$Query)
    $wc = New-Object System.Net.WebClient
    $wc.Encoding = [System.Text.Encoding]::UTF8
    $wc.Headers.Add("Accept", "application/sparql-results+json")
    $wc.Headers.Add("Content-Type", "application/x-www-form-urlencoded; charset=utf-8")
    $body = "query=" + [System.Uri]::EscapeDataString($Query)
    $raw = $wc.UploadString($Endpoint, "POST", $body)
    return ($raw | ConvertFrom-Json)
}

Write-Host "=== [Agente 2: Coleta] Iniciando coleta SIOP SPARQL (2023-2026) ==="

$SiopEndpoint = "https://www1.siop.planejamento.gov.br/sparql/"
$SiopYears = @(2023, 2024, 2025, 2026)
$SiopRowsGnd3 = @()
$SiopRowsElem30 = @()

foreach ($yr in $SiopYears) {
    Write-Host " -> Consultando SIOP Ação 2000 / GND 3 — Exercício $yr..."
    $qGnd3 = @"
PREFIX loa: <http://vocab.e.gov.br/2013/09/loa#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?codUO ?nomeUO
       (SUM(?ploa) AS ?projetoLei)
       (SUM(?dotIni) AS ?dotacaoInicial)
       (SUM(?dotAtual) AS ?leiMaisCredito)
       (SUM(?emp) AS ?empenhado)
       (SUM(?liq) AS ?liquidado)
       (SUM(?pag) AS ?pago)
WHERE {
  GRAPH <http://orcamento.dados.gov.br/$yr/> {
    ?i a loa:ItemDespesa ;
       loa:temAcao <http://orcamento.dados.gov.br/id/$yr/Acao/2000> ;
       loa:temGND <http://orcamento.dados.gov.br/id/$yr/GrupoNatDespesa/3> ;
       loa:temUnidadeOrcamentaria ?uo ;
       loa:valorProjetoLei ?ploa ;
       loa:valorDotacaoInicial ?dotIni ;
       loa:valorLeiMaisCredito ?dotAtual ;
       loa:valorEmpenhado ?emp ;
       loa:valorLiquidado ?liq ;
       loa:valorPago ?pag .
    ?uo loa:codigo ?codUO ;
        rdfs:label ?nomeUO .
  }
}
GROUP BY ?codUO ?nomeUO
ORDER BY DESC(?leiMaisCredito)
"@
    $resp = Invoke-SparqlUtf8 -Endpoint $SiopEndpoint -Query $qGnd3
    foreach ($b in $resp.results.bindings) {
        $SiopRowsGnd3 += [PSCustomObject]@{
            exercicio        = $yr
            acao             = "2000"
            gnd              = "3"
            elemento         = "TODOS_GND3"
            codigo_uo        = $b.codUO.value
            nome_uo          = $b.nomeUO.value
            projeto_lei      = [double]$b.projetoLei.value
            dotacao_inicial  = [double]$b.dotacaoInicial.value
            lei_mais_credito = [double]$b.leiMaisCredito.value
            empenhado        = [double]$b.empenhado.value
            liquidado        = [double]$b.liquidado.value
            pago             = [double]$b.pago.value
        }
    }
    Write-Host "    Coletadas $($resp.results.bindings.Count) UOs (GND 3 / Ação 2000) em $yr."

    Write-Host " -> Consultando SIOP Ação 2000 / GND 3 / Elemento 30 (Material de Consumo) — Exercício $yr..."
    $qElem30 = @"
PREFIX loa: <http://vocab.e.gov.br/2013/09/loa#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?codUO ?nomeUO
       (SUM(?ploa) AS ?projetoLei)
       (SUM(?dotIni) AS ?dotacaoInicial)
       (SUM(?dotAtual) AS ?leiMaisCredito)
       (SUM(?emp) AS ?empenhado)
       (SUM(?liq) AS ?liquidado)
       (SUM(?pag) AS ?pago)
WHERE {
  GRAPH <http://orcamento.dados.gov.br/$yr/> {
    ?i a loa:ItemDespesa ;
       loa:temAcao <http://orcamento.dados.gov.br/id/$yr/Acao/2000> ;
       loa:temGND <http://orcamento.dados.gov.br/id/$yr/GrupoNatDespesa/3> ;
       loa:temElementoDespesa <http://orcamento.dados.gov.br/id/$yr/ElementoDespesa/30> ;
       loa:temUnidadeOrcamentaria ?uo ;
       loa:valorProjetoLei ?ploa ;
       loa:valorDotacaoInicial ?dotIni ;
       loa:valorLeiMaisCredito ?dotAtual ;
       loa:valorEmpenhado ?emp ;
       loa:valorLiquidado ?liq ;
       loa:valorPago ?pag .
    ?uo loa:codigo ?codUO ;
        rdfs:label ?nomeUO .
  }
}
GROUP BY ?codUO ?nomeUO
ORDER BY DESC(?leiMaisCredito)
"@
    $resp30 = Invoke-SparqlUtf8 -Endpoint $SiopEndpoint -Query $qElem30
    foreach ($b in $resp30.results.bindings) {
        $SiopRowsElem30 += [PSCustomObject]@{
            exercicio        = $yr
            acao             = "2000"
            gnd              = "3"
            elemento         = "30"
            codigo_uo        = $b.codUO.value
            nome_uo          = $b.nomeUO.value
            projeto_lei      = [double]$b.projetoLei.value
            dotacao_inicial  = [double]$b.dotacaoInicial.value
            lei_mais_credito = [double]$b.leiMaisCredito.value
            empenhado        = [double]$b.empenhado.value
            liquidado        = [double]$b.liquidado.value
            pago             = [double]$b.pago.value
        }
    }
    Write-Host "    Coletadas $($resp30.results.bindings.Count) UOs (Elemento 30 / Ação 2000) em $yr."
}

$SiopGnd3Path = Join-Path $RawDir "siop_acao2000_gnd3_2023_2026.csv"
$SiopElem30Path = Join-Path $RawDir "siop_acao2000_elem30_2023_2026.csv"
$h1 = Save-Utf8Csv -Path $SiopGnd3Path -Rows $SiopRowsGnd3
$h2 = Save-Utf8Csv -Path $SiopElem30Path -Rows $SiopRowsElem30

$Manifest.fontes += @{
    nome = "SIOP Dados Abertos (Orçamento Federal - SPARQL)"
    orgao = "Secretaria de Orçamento Federal (SOF) / Ministério do Planejamento e Orçamento (MPO)"
    url = $SiopEndpoint
    documentacao = "https://www1.siop.planejamento.gov.br/siopdoc/doku.php/acesso_publico:dados_abertos"
    recorte = "Ação 2000 (Administração da Unidade), GND 3 (Outras Despesas Correntes) e Elemento 30 (Material de Consumo), Exercícios 2023-2026"
}
$Manifest.arquivos += @{ arquivo = "data/raw/siop_acao2000_gnd3_2023_2026.csv"; registros = $SiopRowsGnd3.Count; sha256 = $h1 }
$Manifest.arquivos += @{ arquivo = "data/raw/siop_acao2000_elem30_2023_2026.csv"; registros = $SiopRowsElem30.Count; sha256 = $h2 }

Write-Host "=== [Agente 2: Coleta] Iniciando coleta Compras.gov.br (Cesta 9 CATMATs) ==="

$ComprasBase = "https://dadosabertos.compras.gov.br/modulo-pesquisa-preco/1_consultarMaterial"
$CatmatList = @(
    @{ cod = "461889"; nome = "Papel A4 75g Alvura Superior"; grupo = "Expediente" },
    @{ cod = "461828"; nome = "Papel A4 75g pH Alcalino"; grupo = "Expediente" },
    @{ cod = "463581"; nome = "Cafe Torrado Moido Superior"; grupo = "Copa e Cozinha" },
    @{ cod = "606523"; nome = "Cafe Torrado Moido Tipo Unico"; grupo = "Copa e Cozinha" },
    @{ cod = "445485"; nome = "Agua Mineral Sem Gas Retornavel"; grupo = "Copa e Cozinha" },
    @{ cod = "463996"; nome = "Acucar Refinado Branco"; grupo = "Copa e Cozinha" },
    @{ cod = "419219"; nome = "Copo Descartavel 200ml ABNT"; grupo = "Copa e Cozinha" },
    @{ cod = "396196"; nome = "Desinfetante Quaternario Amonio 50%"; grupo = "Higiene e Limpeza" },
    @{ cod = "481018"; nome = "Esponja de Limpeza La de Aco"; grupo = "Higiene e Limpeza" }
)

$ComprasAll = New-Object System.Collections.ArrayList
$ComprasStats = @()

foreach ($item in $CatmatList) {
    $cod = $item.cod
    $coletadosItem = 0
    $totalApiItem = 0
    for ($pag = 1; $pag -le $MaxPagesPerItem; $pag++) {
        $uri = "$ComprasBase`?tipo=codigoItemCatalogo&codigo=$cod&esfera=F&pagina=$pag&tamanhoPagina=$PageSize"
        try {
            # Usa WebClient/HttpClient UTF-8 explicito para evitar mojibake do PowerShell 5.1
            $wc = New-Object System.Net.WebClient
            $wc.Encoding = [System.Text.Encoding]::UTF8
            $wc.Headers.Add("Accept", "application/json")
            $rawText = $wc.DownloadString($uri)
            $resp = $rawText | ConvertFrom-Json
            if ($pag -eq 1) { $totalApiItem = [int]$resp.totalRegistros }
            if ($null -eq $resp.resultado -or $resp.resultado.Count -eq 0) { break }
            foreach ($row in $resp.resultado) {
                $row | Add-Member -NotePropertyName "grupoCusteioEcoSof" -NotePropertyValue $item.grupo -Force
                $row | Add-Member -NotePropertyName "nomeCurtoEcoSof" -NotePropertyValue $item.nome -Force
                [void]$ComprasAll.Add($row)
                $coletadosItem++
            }
            if ([int]$resp.paginasRestantes -le 0) { break }
            Start-Sleep -Milliseconds 200
        } catch {
            Write-Warning "Falha na página $pag do CATMAT $cod : $($_.Exception.Message)"
            break
        }
    }
    Write-Host " -> CATMAT $cod ($($item.nome)): coletados $coletadosItem de $totalApiItem registros federais."
    $ComprasStats += @{
        codigo_catmat = $cod
        nome_curto = $item.nome
        grupo_custeio = $item.grupo
        total_disponivel_api_federal = $totalApiItem
        registros_coletados = $coletadosItem
    }
}

$ComprasRawPath = Join-Path $RawDir "compras_pesquisa_preco_bruto_nao_publicar.json"
$h3 = Save-Utf8Json -Path $ComprasRawPath -Object $ComprasAll

$Manifest.fontes += @{
    nome = "API de Dados Abertos Compras.gov.br (Módulo Pesquisa de Preço - Materiais)"
    orgao = "Secretaria de Gestão e Inovação (SEGES) / Ministério da Gestão e da Inovação em Serviços Públicos (MGI)"
    url = $ComprasBase
    documentacao = "https://dadosabertos.compras.gov.br/swagger-ui/index.html"
    recorte = "Compras da esfera Federal (esfera=F), até $($MaxPagesPerItem * $PageSize) registros mais recentes por item CATMAT (9 itens de custeio administrativo)."
    resumo_por_item = $ComprasStats
}
$Manifest.arquivos += @{
    arquivo = "data/raw/compras_pesquisa_preco_bruto_nao_publicar.json"
    registros = $ComprasAll.Count
    sha256 = $h3
    nota_lgpd = "Arquivo bruto local mantido em .gitignore por conter nomeFornecedor/niFornecedor de MEIs; somente a base saneada pelo Agente LGPD é publicada."
}

$ManifestPath = Join-Path $MetaDir "manifesto_coleta.json"
$null = Save-Utf8Json -Path $ManifestPath -Object $Manifest

Write-Host "=== [Agente 2: Coleta] CONCLUÍDO! SIOP GND3=$($SiopRowsGnd3.Count), SIOP Elem30=$($SiopRowsElem30.Count), Compras=$($ComprasAll.Count) ==="
