"""Monta docs/slides/apresentacao.html a partir dos arquivos em fonte/.

A pasta fonte/ tem os slides como foram feitos no editor de slides
(deck.json com a ordem, deck.css com o estilo e um HTML por slide).
Este script junta tudo num único HTML que abre em qualquer navegador:

    python3 docs/slides/montar_apresentacao.py

Teclas no navegador: → / espaço avança, ← volta, N mostra as notas do
apresentador, F tela cheia. Para gerar o PDF (Chrome ou Chromium):

    google-chrome --headless --no-pdf-header-footer \\
        --print-to-pdf=docs/slides/apresentacao.pdf docs/slides/apresentacao.html
"""

import json
import math
import re
from pathlib import Path

PASTA = Path(__file__).resolve().parent
FONTE = PASTA / "fonte"
SAIDA = PASTA / "apresentacao.html"

# Cores das setas da topologia (classes usadas em <x-connector>).
CORES_SETA = {"c-up": "#1F6F84", "c-down": "#B4461F", "c-ink": "#14212B"}
ESPESSURA_SETA = 3

CSS_VISOR = """
html, body { margin: 0; height: 100%; background: #0B1117; overflow: hidden; }
.quadro { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px;
          transform-origin: 0 0; display: none; }
.quadro.ativo { display: block; }
section { width: 1920px; height: 1080px; box-sizing: border-box;
          overflow: hidden; position: relative; }
section aside { display: none; }
table { border-collapse: collapse; }
th, td { padding: 0.35em 0.6em; border-bottom: 1px solid var(--rule); }
#notas { position: fixed; left: 0; right: 0; bottom: 0; max-height: 35%;
         overflow: auto; padding: 16px 24px; background: rgba(11,17,23,.94);
         color: #E8E4DA; font: 18px/1.45 Inter, Arial, sans-serif; display: none; }
#notas.visivel { display: block; }
#contador { position: fixed; right: 16px; bottom: 12px; color: #8A96A0;
            font: 14px Inter, Arial, sans-serif; }
@page { size: 1920px 1080px; margin: 0; }
@media print {
  html, body { height: auto; overflow: visible; background: none; }
  .quadro { position: static; display: block; transform: none !important;
            break-after: page; }
  .quadro:last-child { break-after: auto; }
  section { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  #notas, #contador { display: none !important; }
}
"""

JS_VISOR = """
const quadros = [...document.querySelectorAll('.quadro')];
const notas = document.getElementById('notas');
const contador = document.getElementById('contador');
let atual = Math.max(0, Math.min(quadros.length - 1,
                     parseInt(location.hash.slice(1) || '1', 10) - 1 || 0));
function ajustar() {
  const s = Math.min(innerWidth / 1920, innerHeight / 1080);
  const x = (innerWidth - 1920 * s) / 2, y = (innerHeight - 1080 * s) / 2;
  quadros.forEach(q => q.style.transform = `translate(${x}px, ${y}px) scale(${s})`);
}
function mostrar(i) {
  atual = Math.max(0, Math.min(quadros.length - 1, i));
  quadros.forEach((q, k) => q.classList.toggle('ativo', k === atual));
  const nota = quadros[atual].querySelector('aside');
  notas.textContent = nota ? nota.textContent.trim() : '';
  contador.textContent = `${atual + 1} / ${quadros.length}`;
  history.replaceState(null, '', '#' + (atual + 1));
}
addEventListener('keydown', e => {
  if (['ArrowRight', 'PageDown', ' ', 'Enter'].includes(e.key)) mostrar(atual + 1);
  else if (['ArrowLeft', 'PageUp', 'Backspace'].includes(e.key)) mostrar(atual - 1);
  else if (e.key === 'Home') mostrar(0);
  else if (e.key === 'End') mostrar(quadros.length - 1);
  else if (e.key === 'n' || e.key === 'N') notas.classList.toggle('visivel');
  else if (e.key === 'f' || e.key === 'F') {
    document.fullscreenElement ? document.exitFullscreen()
                               : document.documentElement.requestFullscreen();
  } else return;
  e.preventDefault();
});
addEventListener('click', e => {
  if (e.target.closest('#notas')) return;
  mostrar(atual + (e.clientX > innerWidth / 2 ? 1 : -1));
});
addEventListener('resize', ajustar);
ajustar();
mostrar(atual);
"""


def seta_svg(achado):
    """Troca um <x-connector> (seta do editor) por uma seta em SVG."""
    atributos = dict(re.findall(r'([\w-]+)="([^"]*)"', achado.group(1)))
    x1, y1, x2, y2 = (float(atributos[k]) for k in ("x1", "y1", "x2", "y2"))
    cor = CORES_SETA.get(atributos.get("class", ""), "#14212B")
    w = ESPESSURA_SETA
    comprimento = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / comprimento, (y2 - y1) / comprimento
    cabeca, meia = 4.4 * w, 2.2 * w
    bx, by = x2 - ux * cabeca, y2 - uy * cabeca
    pontos = [(x2, y2), (bx - uy * meia, by + ux * meia), (bx + uy * meia, by - ux * meia)]
    pontos_txt = " ".join(f"{px:.1f},{py:.1f}" for px, py in pontos)
    return (
        '<svg aria-hidden="true" width="1" height="1" '
        'style="position:absolute; left:0; top:0; overflow:visible">'
        f'<line x1="{x1:g}" y1="{y1:g}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{cor}" '
        f'stroke-width="{w}" stroke-linecap="round"/>'
        f'<polygon points="{pontos_txt}" fill="{cor}" stroke="{cor}" '
        'stroke-width="1" stroke-linejoin="round"/></svg>'
    )


def main():
    deck = json.loads((FONTE / "deck.json").read_text(encoding="utf-8"))
    css_deck = (FONTE / "deck.css").read_text(encoding="utf-8")
    fontes = "\n".join(
        f'<link rel="stylesheet" href="{face["href"]}">' for face in deck["faces"].values()
    )

    quadros = []
    for id_slide in deck["order"]:
        slide = (FONTE / "slides" / f"{id_slide}.html").read_text(encoding="utf-8")
        slide = re.sub(r"<x-connector([^>]*)></x-connector>", seta_svg, slide)
        quadros.append(f'<div class="quadro">\n{slide.strip()}\n</div>')

    pagina = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{deck["title"]}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{fontes}
<style>
{css_deck}
{CSS_VISOR}
</style>
</head>
<body>
<!-- Gerado por montar_apresentacao.py a partir de fonte/. Edite a fonte, não este arquivo. -->
{chr(10).join(quadros)}
<div id="notas"></div>
<div id="contador"></div>
<script>
{JS_VISOR}
</script>
</body>
</html>
"""
    SAIDA.write_text(pagina, encoding="utf-8")
    print(f"{SAIDA.relative_to(PASTA.parent.parent)}: {len(quadros)} slides")


if __name__ == "__main__":
    main()
