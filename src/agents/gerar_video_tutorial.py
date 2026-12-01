# -*- coding: utf-8 -*-
"""
ECO-SOF — Gerador de Vídeo Tutorial Narrado (MP4 H.264 + AAC)
Usa a voz nativa pt-BR do Windows (Microsoft Maria Desktop) para gerar narração
didática para leigos e combina com quadros HD (1280x720) de letras grandes e os
gráficos oficiais do projeto via ffmpeg (imageio_ffmpeg).
"""

from __future__ import annotations
import subprocess
import tempfile
import textwrap
import wave
from pathlib import Path
from typing import List, Dict, Any
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg


CENAS: List[Dict[str, Any]] = [
    {
        "id": "01_capa",
        "titulo": "1. O que é o ECO-SOF?",
        "subtitulo": "Eficiência no Custeio Público sem Cortar Serviços ao Cidadão",
        "bullets": [
            "• SOF = Secretaria de Orçamento Federal (organiza o Orçamento da União).",
            "• Foco exclusivo na Ação 2000: gastos internos de escritório, café, limpeza e energia.",
            "• Regra de Ouro: 0% de corte em vacinas, escolas, bolsas ou políticas finalísticas.",
        ],
        "imagem": None,
        "narracao": (
            "Olá! Bem-vindo ao vídeo tutorial do projeto ECO-SOF, desenvolvido para o Prêmio da Secretaria de Orçamento Federal. "
            "A ideia central é simples: usar dados abertos e Inteligência Artificial explicável para economizar dinheiro na manutenção interna dos órgãos públicos, "
            "a chamada Ação 2000, sem cortar nenhum centavo de saúde, educação ou benefícios ao cidadão."
        ),
    },
    {
        "id": "02_problema",
        "titulo": "2. O Problema: Compras e Orçamento Não Conversam",
        "subtitulo": "Dispersão de Preços na Ponta (Compras.gov.br) + Crédito Ocioso no SIOP",
        "bullets": [
            "• Compras avulsas (SISPP) pagam 9,73% de sobrepreço — 3,4x mais que Atas (SISRP).",
            "• No SIOP (2025): R$ 12,55 bi autorizados; R$ 2,85 bi são Restos a Pagar (contratos ativos).",
            "• Mas R$ 134,37 milhões nunca foram empenhados e caducaram sem uso.",
        ],
        "imagem": "visuals/fig2_siop_execucao_empocamento.png",
        "narracao": (
            "Quando olhamos para os dados oficiais de 2023 a 2026, vemos dois vazamentos. "
            "Na ponta, órgãos diferentes compram o mesmo café ou papel A4 pagando preços muito distintos, sobretudo quando compram sozinhos, fora de Atas compartilhadas. "
            "No orçamento, o sistema SIOP mostra que quase tudo é empenhado em contratos, que são os Restos a Pagar e não podem ser tocados. "
            "Porém, 134 milhões de reais em 2025 nunca foram sequer empenhados e perderam a validade."
        ),
    },
    {
        "id": "03_multiagentes_lgpd",
        "titulo": "3. Arquitetura de 6 Agentes Especialistas e Escudo LGPD",
        "subtitulo": "Privacidade desde a Concepção (0 Dados Pessoais Publicados)",
        "bullets": [
            "• 6 Agentes: Orçamento → Coleta → Guardião LGPD → Cientista IA → Visualização → Auditor.",
            "• Achado real: 204 MEIs (nomes civis de pessoa física) e 1 CPF nos dados brutos.",
            "• Todos os dados pessoais foram removidos via Allowlist antes da publicação.",
        ],
        "imagem": None,
        "narracao": (
            "Para garantir rigor e segurança, o ECO-SOF funciona com seis agentes especialistas em linha de montagem. "
            "Um destaque importante é o Agente Guardião da LGPD: mesmo usando apenas dados abertos do governo, ele detectou 204 microempreendedores individuais com nome civil de pessoa física e um CPF nos dados brutos. "
            "Aplicamos uma lista fechada de colunas e removemos todos os identificadores antes de publicar qualquer base."
        ),
    },
    {
        "id": "04_rigor_micro",
        "titulo": "4. Comparação Justa ('Maçã com Maçã') e IA Explicável",
        "subtitulo": "Economia Conservadora de 3,98% a 6,43% (100% do Volume Mantido)",
        "bullets": [
            "• 5 Chaves: mesmo CATMAT + embalagem + tamanho + medida + ano (1.422 compras).",
            "• 82 erros de cadastro separados para não inflar artificialmente a economia.",
            "• Mediana, Q3 (os 25% mais caros) e Isolation Forest (IA) identificam 94 anomalias.",
        ],
        "imagem": "visuals/fig1_dispersao_economia_catmat.png",
        "narracao": (
            "Para não exagerar nenhum número, comparamos apenas compras idênticas em cinco chaves: mesmo item, embalagem, tamanho, unidade de medida e ano. "
            "Separamos 82 registros com suspeita de erro de cadastro. "
            "Usando mediana, terceiro quartil e o algoritmo Isolation Forest, comprovamos uma economia de 4,03 a 6,51 milhões de reais apenas nessa cesta, "
            "mostrando que compras avulsas têm dispersão 3,4 vezes maior que Atas de Registro de Preços."
        ),
    },
    {
        "id": "05_matriz",
        "titulo": "5. Inovação Inédita: Matriz Micro × Macro ECO-SOF",
        "subtitulo": "Cruzamento Direto Compras.gov.br (codigoOrgao) × SIOP (codigo_uo)",
        "bullets": [
            "• Diagnóstico cirúrgico por órgão (sem cortes lineares cegos).",
            "• Ação Dupla (ex.: Polícia Federal, Exército): melhorar preço e execução.",
            "• Benchmark (ex.: Marinha, FIOCRUZ): alta execução (> 88%) e preços competitivos.",
        ],
        "imagem": "visuals/fig4_matriz_ecosop_micro_macro.png",
        "narracao": (
            "O grande diferencial inédito do projeto é a Matriz ECO-SOF, que liga o código do órgão comprador ao código da Unidade Orçamentária no SIOP. "
            "Assim, o gestor sabe exatamente quem precisa aderir a atas de preço, quem precisa ajustar o cronograma de execução, como a EMBRAPA, "
            "e quem já é referência de eficiência, como a Marinha e a FIOCRUZ."
        ),
    },
    {
        "id": "06_intervencoes",
        "titulo": "6. Três Intervenções Simples Sem Prejuízo ao Governo",
        "subtitulo": "Economia Direta + Remanejamento de Crédito Nunca Empenhado",
        "bullets": [
            "• Intervenção 1: Teto Q3 e adesão a Atas (R$ 4,03–6,51 mi; Elem. 30: R$ 2,88–5,76 mi/ano).",
            "• Intervenção 2: Juntar microcompras por estado (+R$ 490,8 mil de ganho de escala).",
            "• Intervenção 3: Remanejar 90% do saldo nunca empenhado em 14 UOs (R$ 66,86 mi).",
        ],
        "imagem": "visuals/fig5_sintese_intervencoes_economia.png",
        "narracao": (
            "Traduzimos o diagnóstico em três ações simples. Primeira: usar o terceiro quartil como referência para adesão a atas compartilhadas, mantendo 100% da quantidade comprada. "
            "Segunda: agrupar pequenas compras por estado para ganhar desconto de escala. "
            "Terceira: nas 14 unidades que deixam crédito parado sem empenho de forma recorrente, remanejar 90% dessa sobra antes do fim do ano, liberando 66,86 milhões de reais sem tocar em nenhum contrato ativo."
        ),
    },
    {
        "id": "07_replicabilidade",
        "titulo": "7. Modelo Replicável para Outros Tipos de Gastos",
        "subtitulo": "Expansão Paramétrica com Dados Reais do SIOP 2025 (GND 3)",
        "bullets": [
            "• Onda 1 (Ação 2000 — 5 Elementos = R$ 8,84 bi): R$ 28,99 a R$ 73,69 milhões/ano.",
            "• Onda 2 (Universo Federal GND 3 = R$ 84,43 bi): R$ 471,51 mi a R$ 1,06 bilhão/ano.",
            "• Protege 100% dos salários (Pisos CCT) e replica para Estados e Municípios via PNCP.",
        ],
        "imagem": "visuals/fig6_expansao_replicabilidade.png",
        "narracao": (
            "Mais do que um estudo pontual, o ECO-SOF é um modelo replicável. "
            "Simulamos sua expansão sobre dados reais do SIOP 2025 para serviços, tecnologia da informação, passagens e locação de mão de obra, preservando integralmente salários e entregas. "
            "Na Ação 2000 o potencial chega a 73,7 milhões por ano, e em todo o custeio federal varia de 471 milhões a 1,06 bilhão de reais por ano, podendo ainda ser replicado para estados e municípios via PNCP."
        ),
    },
    {
        "id": "08_conclusao",
        "titulo": "8. Tudo Aberto, Auditado e Pronto no GitHub",
        "subtitulo": "Reprodutibilidade Total com Custo Zero de Licenciamento",
        "bullets": [
            "• Agente Revisor independente: 8/8 verificações APROVADAS e 3/3 testes OK.",
            "• Código, bases saneadas (CSV/Excel), Dashboard, Glossário e Relatórios no GitHub.",
            "• Obrigado! Navegue pelos links da apresentação para explorar cada entregável.",
        ],
        "imagem": None,
        "narracao": (
            "Todo o código, as bases abertas livres de dados pessoais, o dashboard interativo, o glossário e o parecer do Agente Revisor estão publicados no GitHub com custo zero de licença. "
            "Muito obrigado por assistir, e aproveite os links da apresentação para explorar todos os resultados!"
        ),
    },
]


def _get_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold
        else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def render_frame(cena: Dict[str, Any], project_root: Path, out_png: Path) -> None:
    W, H = 1280, 720
    img = Image.new("RGB", (W, H), "#F8FAFC")
    draw = ImageDraw.Draw(img)

    # Header navy
    draw.rectangle([0, 0, W, 118], fill="#0F294A")
    draw.rectangle([0, 114, W, 120], fill="#0F766E")

    f_tag = _get_font(20, bold=True)
    f_title = _get_font(34, bold=True)
    f_sub = _get_font(22, bold=False)
    f_bul = _get_font(24, bold=False)
    f_foot = _get_font(17, bold=False)

    draw.text((40, 14), "ECO-SOF · VÍDEO TUTORIAL (PRÊMIO SOF)", font=f_tag, fill="#5EEAD4")
    draw.text((40, 44), cena["titulo"], font=f_title, fill="#FFFFFF")
    draw.text((40, 86), cena["subtitulo"], font=f_sub, fill="#CBD5E1")

    if cena["imagem"]:
        # Texto resumido no topo + gráfico grande embaixo
        y = 136
        for b in cena["bullets"]:
            for ln in textwrap.wrap(b, width=88):
                draw.text((44, y), ln, font=_get_font(21, bold=False), fill="#0F172A")
                y += 28
        chart_path = project_root / cena["imagem"]
        chart_img = Image.open(chart_path).convert("RGB")
        avail_w, avail_h = W - 80, H - y - 46
        chart_img.thumbnail((avail_w, avail_h), Image.Resampling.LANCZOS)
        cx = (W - chart_img.width) // 2
        cy = y + (avail_h - chart_img.height) // 2
        draw.rectangle([cx - 3, cy - 3, cx + chart_img.width + 3, cy + chart_img.height + 3], outline="#CBD5E1", width=2)
        img.paste(chart_img, (cx, cy))
    else:
        # Card grande centralizado com bullets bem grandes
        draw.rounded_rectangle([44, 155, W - 44, H - 70], radius=16, fill="#FFFFFF", outline="#CBD5E1", width=2)
        draw.rectangle([44, 155, 56, H - 70], fill="#0F766E")
        y = 205
        for b in cena["bullets"]:
            for ln in textwrap.wrap(b, width=64):
                draw.text((86, y), ln, font=_get_font(29, bold=False), fill="#0F172A")
                y += 42
            y += 26

    draw.rectangle([0, H - 36, W, H], fill="#0F294A")
    draw.text((40, H - 28), "github.com/welles-abreu/eco-sof-premio-sof  |  Dados Abertos SIOP + Compras.gov.br  |  0 PII (LGPD)", font=f_foot, fill="#CBD5E1")
    img.save(out_png)


def gerar_wav_windows(texto: str, out_wav: Path) -> float:
    ps = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$s.SelectVoice('Microsoft Maria Desktop'); "
        "$s.Rate = 1; "
        f"$s.SetOutputToWaveFile('{str(out_wav)}'); "
        f"$s.Speak('{texto.replace(chr(39), chr(39)*2)}'); "
        "$s.Dispose()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    with wave.open(str(out_wav), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def gerar_video_tutorial(project_root: Path) -> Path:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    out_mp4 = project_root / "presentation" / "video_tutorial_ecosop.mp4"

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        clips: List[Path] = []
        for cena in CENAS:
            png = tmp_dir / f"{cena['id']}.png"
            wav = tmp_dir / f"{cena['id']}.wav"
            seg = tmp_dir / f"{cena['id']}.mp4"
            render_frame(cena, project_root, png)
            dur = gerar_wav_windows(cena["narracao"], wav) + 0.5
            subprocess.run(
                [
                    ffmpeg, "-y",
                    "-loop", "1", "-i", str(png),
                    "-i", str(wav),
                    "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k",
                    "-t", f"{dur:.2f}",
                    "-shortest",
                    str(seg),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            clips.append(seg)

        concat_txt = tmp_dir / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{c.as_posix()}'" for c in clips), encoding="utf-8")
        subprocess.run(
            [
                ffmpeg, "-y",
                "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                "-c", "copy", "-movflags", "+faststart",
                str(out_mp4),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    return out_mp4


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    mp4 = gerar_video_tutorial(root)
    print("Video tutorial gerado:", mp4, "| Tamanho MB:", round(mp4.stat().st_size / (1024 * 1024), 2))
