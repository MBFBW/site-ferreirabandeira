#!/usr/bin/env python3
"""Gera as imagens de um carrossel (1080x1350) a partir de um arquivo JSON.

Uso:  python3 tools/redes/gerar.py caminho/post.json pasta/de/saida

Formato do JSON:
{
  "slides": [
    {"tipo": "capa", "emoji": "🎄", "tag": "Pais separados",
     "titulo": "...", "subtitulo": "..."},
    {"tipo": "mito", "frase": "...", "paragrafos": ["..."], "lei": "Código Civil, art. ..."},
    {"tipo": "verdade", "frase": "...", "paragrafos": ["..."], "lei": "..."},
    {"tipo": "texto", "tag": "...", "titulo": "...", "paragrafos": ["..."], "lei": "..."},
    {"tipo": "fechamento", "tag": "...", "titulo": "...", "itens": ["..."]}
  ]
}
Campo opcional "formato": "carrossel" (padrão, 1080x1350) ou "story" (1080x1920, com
espaço livre embaixo para a figurinha de link). Com um único slide, o contador "1/1" some.
Textos aceitam <b>negrito</b>. Gera 1.jpg, 2.jpg... na pasta de saída.
Requer Playwright (Node) e as fontes Montserrat e Bitter instaladas.
"""
import json, os, subprocess, sys, tempfile, html as H

AQUI = os.path.dirname(os.path.abspath(__file__))

RODAPE = ('<div class="foot"><div class="logo">FERREIRA<span class="bar"></span>'
          '<div class="b">BANDEIRA<small>ADVOCACIA</small></div></div>'
          '<div class="oab">Maurício Barreto de Ferreira Bandeira<br>OAB/PR 88.257 · '
          '<span class="site">ferreirabandeira.adv.br</span></div></div>')


def ps(lista):
    return ''.join(f'<p>{t}</p>' for t in lista or [])


def lei(s):
    return f'<div class="lei">{s.get("lei")}</div>' if s.get('lei') else ''


def slide(s, i, n):
    num = f'<div class="n">{i}/{n}</div>' if n > 1 else ''
    t = s['tipo']
    if t == 'capa':
        corpo = (f'<div class="big">{s.get("emoji", "")}</div>'
                 f'<div class="tag">{s.get("tag", "")}</div><h1>{s["titulo"]}</h1>'
                 f'<p style="font-size:44px;color:var(--muted)">{s.get("subtitulo", "")}</p>'
                 '<div class="swipe">Arraste para o lado →</div>')
    elif t in ('mito', 'verdade'):
        corpo = (f'<div class="stamp {t}">{t.upper()}</div>'
                 f'<div class="quote">“{s["frase"]}”</div>{ps(s.get("paragrafos"))}{lei(s)}')
    elif t == 'texto':
        corpo = (f'<div class="tag">{s.get("tag", "")}</div><h2>{s["titulo"]}</h2>'
                 f'{ps(s.get("paragrafos"))}{lei(s)}')
    elif t == 'fechamento':
        itens = ''.join(f'<p>{x}</p>' for x in s.get('itens', []))
        corpo = (f'<div class="tag">{s.get("tag", "")}</div><h2>{s["titulo"]}</h2>'
                 f'<div class="list">{itens}</div>'
                 '<div class="cta" style="font-size:36px;padding:26px 36px;margin-top:6px">'
                 'Salve e compartilhe com quem precisa 💬</div>'
                 '<p style="font-size:31px;color:var(--muted);margin-top:26px;line-height:1.4">'
                 'Ficou com dúvida? Comente ou envie uma mensagem.<br>'
                 'Mais conteúdos em <span class="site">ferreirabandeira.adv.br</span></p>')
    else:
        raise SystemExit(f'tipo de slide desconhecido: {t}')
    return f'<section class="s" id="s{i}">{num}{corpo}{RODAPE}</section>'


def main():
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    saida = os.path.abspath(sys.argv[2])
    os.makedirs(saida, exist_ok=True)
    css = open(os.path.join(AQUI, 'estilo.css'), encoding='utf-8').read()
    css += ('\n.list p{padding-left:56px;position:relative;font-size:36px;margin-bottom:22px}')
    story = spec.get('formato') == 'story'
    W, Hh = 1080, (1920 if story else 1350)
    if story:
        css += ('\n.s{height:1920px;padding-top:230px}.foot{bottom:130px}.n{top:150px}'
                '.swipe{display:none}')
    sl = spec['slides']
    corpo = ''.join(slide(s, i + 1, len(sl)) for i, s in enumerate(sl))
    doc = f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>{css}</style></head><body>{corpo}</body></html>'
    tmp = tempfile.mkdtemp()
    open(os.path.join(tmp, 'p.html'), 'w', encoding='utf-8').write(doc)
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
          f"const p=await b.newPage({{viewport:{{width:{W},height:{Hh}}}}});"
          f"await p.goto('file://{tmp}/p.html');await p.waitForTimeout(500);"
          f"for(let i=1;i<={len(sl)};i++){{await p.locator('#s'+i).screenshot({{path:'{tmp}/'+i+'.png'}});}}"
          "await b.close();})();")
    open(os.path.join(tmp, 'r.js'), 'w').write(js)
    subprocess.run(['node', os.path.join(tmp, 'r.js')], check=True, cwd=tmp)
    from PIL import Image
    for i in range(1, len(sl) + 1):
        Image.open(f'{tmp}/{i}.png').convert('RGB').save(f'{saida}/{i}.jpg', quality=90, optimize=True)
    # aviso de transbordamento: texto encostando no rodapé
    print(f'{len(sl)} imagens em {saida}')


if __name__ == '__main__':
    main()
