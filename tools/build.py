#!/usr/bin/env python3
"""Gera o site ferreirabandeira.adv.br.

Uso:  python3 tools/build.py
Fonte única do layout: tools/home.tpl.html (cabeçalho, contato, rodapé).
Conteúdo: tools/servicos.py (páginas de serviço) e conteudo/artigos/*.json (artigos).

Para publicar um novo artigo: crie conteudo/artigos/AAAA-MM-DD-slug.json com os campos
slug, area, data (AAAA-MM-DD), titulo, resumo e corpo (HTML com <p>, <h4>, <ul> e <p class="lei">)
e rode este script. Ele refaz a página inicial, as páginas de artigo, o índice e o sitemap.
"""
import os, re, json, glob, html, datetime, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
from servicos import SERVICOS

SITE = 'https://ferreirabandeira.adv.br'
V = __import__('hashlib').md5(b''.join(open(os.path.join(RAIZ, 'assets', n), 'rb').read() for n in ('site.css', 'site.js', 'logo3d.js'))).hexdigest()[:8]  # muda sempre que estilo ou script mudam
MESES = ['jan.', 'fev.', 'mar.', 'abr.', 'maio', 'jun.', 'jul.', 'ago.', 'set.', 'out.', 'nov.', 'dez.']
AREA_LINK = {'Família': '/direito-de-familia/', 'Direito Imobiliário': '/direito-imobiliario/',
             'Condomínios': '/condominios/', 'Execuções': '/execucoes/', 'Direito Civil': '/#areas'}

TPL = open(os.path.join(RAIZ, 'tools', 'home.tpl.html'), encoding='utf-8').read()


def pedaco(inicio, fim):
    i = TPL.index(inicio)
    return TPL[i:TPL.index(fim, i) + len(fim)]


HEADER = pedaco('<header class="top"', '</header>')
CONTATO = pedaco('<section class="band contato"', '</section>')
WAFLOAT = pedaco('<a class="call-float', '</a>') + '\n' + pedaco('<a class="wa-float', '</a>')

SELOS = '<section class="selos-faixa" aria-label="Selos de confiança">\n  <div class="wrap selos-grid">\n    <a class="selo-m" href="https://cna.oab.org.br/" target="_blank" rel="noopener"><span class="medalha"><svg viewBox="0 0 120 120" role="img" aria-label="Inscrição ativa na OAB/PR número 88.257"><rect x="22" y="6" width="76" height="108" rx="3" fill="#14284B"/><rect x="22" y="6" width="76" height="108" rx="3" fill="none" stroke="#ECA151" stroke-opacity=".5"/>\n<text x="60" y="30" text-anchor="middle" style="font-family:Manrope,Segoe UI,sans-serif;font-size:11px;font-weight:600;letter-spacing:0px" fill="#ECA151">inscrição</text><text x="60" y="44" text-anchor="middle" style="font-family:Roboto Slab,Georgia,serif;font-size:13px;font-weight:700;letter-spacing:1.5px" fill="#fff">ATIVA</text><text x="60" y="70" text-anchor="middle" style="font-family:Roboto Slab,Georgia,serif;font-size:15px;font-weight:700;letter-spacing:0px" fill="#fff">OAB/PR</text><text x="60" y="88" text-anchor="middle" style="font-family:Roboto Slab,Georgia,serif;font-size:17px;font-weight:700;letter-spacing:0px" fill="#ECA151">88.257</text><rect x="22" y="96" width="76" height="18" fill="#ECA151"/><text x="60" y="109" text-anchor="middle" style="font-family:Manrope,Segoe UI,sans-serif;font-size:9.5px;font-weight:700;letter-spacing:1.2px" fill="#0B1730">ADVOGADO</text></svg></span><b>Inscrição ativa</b><small>Confira no Cadastro Nacional da OAB</small></a>\n    <div class="selo-m destaque"><span class="medalha"><svg viewBox="0 0 120 120" role="img" aria-label="Mais de 10 anos de experiência na advocacia"><defs><linearGradient id="ouro10" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FBD99A"/><stop offset=".45" stop-color="#ECA151"/><stop offset=".7" stop-color="#B8701F"/><stop offset="1" stop-color="#F6C27A"/></linearGradient><radialGradient id="azul10" cx=".5" cy=".38" r=".65"><stop offset="0" stop-color="#2A4C86"/><stop offset=".6" stop-color="#14284B"/><stop offset="1" stop-color="#0B1730"/></radialGradient><linearGradient id="fita10" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3B467"/><stop offset="1" stop-color="#D98A35"/></linearGradient></defs><path d="M38 84 30 116l11-6 7 9 8-30Z" fill="#B8701F"/><path d="M82 84l8 32-11-6-7 9-8-30Z" fill="#B8701F"/><polygon points="110.0,54.0 106.1,60.1 108.3,66.9 103.0,71.8 103.3,79.0 96.9,82.3 95.4,89.4 88.3,90.9 85.0,97.3 77.8,97.0 72.9,102.3 66.1,100.1 60.0,104.0 53.9,100.1 47.1,102.3 42.2,97.0 35.0,97.3 31.7,90.9 24.6,89.4 23.1,82.3 16.7,79.0 17.0,71.8 11.7,66.9 13.9,60.1 10.0,54.0 13.9,47.9 11.7,41.1 17.0,36.2 16.7,29.0 23.1,25.7 24.6,18.6 31.7,17.1 35.0,10.7 42.2,11.0 47.1,5.7 53.9,7.9 60.0,4.0 66.1,7.9 72.9,5.7 77.8,11.0 85.0,10.7 88.3,17.1 95.4,18.6 96.9,25.7 103.3,29.0 103.0,36.2 108.3,41.1 106.1,47.9" fill="url(#ouro10)"/><circle cx="60" cy="54" r="43" fill="url(#azul10)"/><circle cx="60" cy="54" r="39.5" fill="none" stroke="#ECA151" stroke-width=".8" stroke-dasharray="1.5 2" opacity=".8"/><ellipse cx="30.6" cy="71.0" rx="2.2" ry="5" transform="rotate(265 30.6 71.0)" fill="url(#ouro10)" opacity=".95"/><ellipse cx="27.5" cy="63.9" rx="2.2" ry="5" transform="rotate(278 27.5 63.9)" fill="url(#ouro10)" opacity=".95"/><ellipse cx="26.1" cy="56.4" rx="2.2" ry="5" transform="rotate(291 26.1 56.4)" fill="url(#ouro10)" opacity=".95"/><ellipse cx="26.4" cy="48.7" rx="2.2" ry="5" transform="rotate(304 26.4 48.7)" fill="url(#ouro10)" opacity=".95"/><ellipse cx="28.5" cy="41.3" rx="2.2" ry="5" transform="rotate(317 28.5 41.3)" fill="url(#ouro10)" opacity=".95"/><ellipse cx="32.1" cy="34.5" rx="2.2" ry="5" transform="rotate(330 32.1 34.5)" fill="url(#ouro10)" opacity=".95"/><ellipse cx="89.4" cy="71.0" rx="2.2" ry="5" transform="rotate(95 89.4 71.0)" fill="url(#ouro10)" opacity=".95"/><ellipse cx="92.5" cy="63.9" rx="2.2" ry="5" transform="rotate(82 92.5 63.9)" fill="url(#ouro10)" opacity=".95"/><ellipse cx="93.9" cy="56.4" rx="2.2" ry="5" transform="rotate(69 93.9 56.4)" fill="url(#ouro10)" opacity=".95"/><ellipse cx="93.6" cy="48.7" rx="2.2" ry="5" transform="rotate(56 93.6 48.7)" fill="url(#ouro10)" opacity=".95"/><ellipse cx="91.5" cy="41.3" rx="2.2" ry="5" transform="rotate(43 91.5 41.3)" fill="url(#ouro10)" opacity=".95"/><ellipse cx="87.9" cy="34.5" rx="2.2" ry="5" transform="rotate(30 87.9 34.5)" fill="url(#ouro10)" opacity=".95"/><polygon points="50.0,21.4 51.0,23.7 53.4,23.9 51.5,25.5 52.1,27.9 50.0,26.6 47.9,27.9 48.5,25.5 46.6,23.9 49.0,23.7" fill="url(#ouro10)"/><polygon points="60.0,16.9 61.2,19.8 64.4,20.1 62.0,22.1 62.7,25.2 60.0,23.6 57.3,25.2 58.0,22.1 55.6,20.1 58.8,19.8" fill="url(#ouro10)"/><polygon points="70.0,21.4 71.0,23.7 73.4,23.9 71.5,25.5 72.1,27.9 70.0,26.6 67.9,27.9 68.5,25.5 66.6,23.9 69.0,23.7" fill="url(#ouro10)"/><text x="60" y="38" text-anchor="middle" style="font-family:Manrope,Segoe UI,sans-serif;font-size:7.5px;font-weight:800;letter-spacing:1.6px" fill="#DCE3EE">MAIS DE</text><text x="60" y="68" text-anchor="middle" style="font-family:Roboto Slab,Georgia,serif;font-size:31px;font-weight:700" fill="url(#ouro10)">10</text><path d="M10 76h12l-4 6 4 6H10l3-6Z" fill="#B8701F"/><path d="M110 76H98l4 6-4 6h12l-3-6Z" fill="#B8701F"/><path d="M18 73h84v14H18Z" fill="url(#fita10)"/><path d="M18 87l4 3v-3ZM102 87l-4 3v-3Z" fill="#8A5216"/><text x="60" y="82.6" text-anchor="middle" textLength="76" lengthAdjust="spacingAndGlyphs" style="font-family:Manrope,Segoe UI,sans-serif;font-size:7.2px;font-weight:800" fill="#0B1730">ANOS DE EXPERIÊNCIA</text></svg></span><b>Mais de 10 anos</b><small>De experiência na advocacia</small></div>\n    <a class="selo-m" href="/direito-de-familia/"><span class="medalha"><svg viewBox="0 0 120 120" role="img" aria-label="Foco em Direito de Família"><rect x="14" y="14" width="92" height="92" rx="12" fill="#0B1730"/>\n<text x="60" y="36" text-anchor="middle" style="font-family:Manrope,Segoe UI,sans-serif;font-size:8.5px;font-weight:700;letter-spacing:1.5px" fill="#C9D3E3">FOCO EM</text><text x="60" y="58" text-anchor="middle" style="font-family:Roboto Slab,Georgia,serif;font-size:17px;font-weight:700;letter-spacing:0px" fill="#fff">DIREITO</text><text x="60" y="76" text-anchor="middle" style="font-family:Roboto Slab,Georgia,serif;font-size:13px;font-weight:700;letter-spacing:0px" fill="#ECA151">DE FAMÍLIA</text><rect x="40" y="84" width="40" height="1.5" fill="#ECA151"/><text x="60" y="97" text-anchor="middle" style="font-family:Manrope,Segoe UI,sans-serif;font-size:8px;font-weight:500;letter-spacing:0px" fill="#C9D3E3">atuação principal</text></svg></span><b>Direito de Família</b><small>Área de atuação principal</small></a>\n    <div class="selo-m"><span class="medalha"><svg viewBox="0 0 120 120" role="img" aria-label="Pós-graduado em Negócios Imobiliários e em Direito Constitucional"><defs><linearGradient id="prata" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F4F6F9"/><stop offset=".5" stop-color="#B9C2CF"/><stop offset="1" stop-color="#EEF1F5"/></linearGradient></defs>\n<rect x="16" y="10" width="88" height="100" rx="2" fill="url(#prata)"/><rect x="21" y="15" width="78" height="90" fill="#fff"/>\n<text x="60" y="32" text-anchor="middle" style="font-family:Roboto Slab,Georgia,serif;font-size:11px;font-weight:600;letter-spacing:0px" fill="#14284B">Pós-graduação</text><rect x="16" y="40" width="88" height="34" fill="#14284B"/><text x="60" y="54" text-anchor="middle" style="font-family:Roboto Slab,Georgia,serif;font-size:9.9px;font-weight:700;letter-spacing:1px" fill="#ECA151">NEGÓCIOS</text><text x="60" y="68" text-anchor="middle" style="font-family:Roboto Slab,Georgia,serif;font-size:9.5px;font-weight:700;letter-spacing:0.5px" fill="#fff">IMOBILIÁRIOS</text><text x="60" y="86" text-anchor="middle" style="font-family:Manrope,Segoe UI,sans-serif;font-size:9px;font-weight:500;letter-spacing:0px" fill="#14284B">e Direito</text><text x="60" y="98" text-anchor="middle" style="font-family:Manrope,Segoe UI,sans-serif;font-size:10px;font-weight:700;letter-spacing:0px" fill="#14284B">Constitucional</text></svg></span><b>Pós-graduado</b><small>Negócios Imobiliários e Direito Constitucional</small></div>\n    <a class="selo-m" href="/politica-de-privacidade/"><span class="medalha"><svg viewBox="0 0 120 120" role="img" aria-label="Dados protegidos conforme a LGPD"><path d="M60 12 86 22v28c0 22-11 36-26 46C45 86 34 72 34 50V22Z" fill="#14284B" stroke="#ECA151" stroke-width="2"/><ellipse cx="98.0" cy="84" rx="3" ry="7" transform="rotate(-35 98.0 84)" fill="#ECA151"/><ellipse cx="96.8" cy="71" rx="3" ry="7" transform="rotate(-26 96.8 71)" fill="#ECA151"/><ellipse cx="95.6" cy="58" rx="3" ry="7" transform="rotate(-17 95.6 58)" fill="#ECA151"/><ellipse cx="94.4" cy="45" rx="3" ry="7" transform="rotate(-8 94.4 45)" fill="#ECA151"/><ellipse cx="93.2" cy="32" rx="3" ry="7" transform="rotate(1 93.2 32)" fill="#ECA151"/><ellipse cx="22.0" cy="84" rx="3" ry="7" transform="rotate(35 22.0 84)" fill="#ECA151"/><ellipse cx="23.200000000000003" cy="71" rx="3" ry="7" transform="rotate(26 23.200000000000003 71)" fill="#ECA151"/><ellipse cx="24.4" cy="58" rx="3" ry="7" transform="rotate(17 24.4 58)" fill="#ECA151"/><ellipse cx="25.6" cy="45" rx="3" ry="7" transform="rotate(8 25.6 45)" fill="#ECA151"/><ellipse cx="26.799999999999997" cy="32" rx="3" ry="7" transform="rotate(-1 26.799999999999997 32)" fill="#ECA151"/>\n<text x="60" y="40" text-anchor="middle" style="font-family:Manrope,Segoe UI,sans-serif;font-size:8px;font-weight:700;letter-spacing:1.5px" fill="#C9D3E3">DADOS</text><text x="60" y="59" text-anchor="middle" style="font-family:Roboto Slab,Georgia,serif;font-size:17px;font-weight:700;letter-spacing:0px" fill="#ECA151">LGPD</text><text x="60" y="72" text-anchor="middle" style="font-family:Manrope,Segoe UI,sans-serif;font-size:6.5px;font-weight:700;letter-spacing:0.8px" fill="#fff">PROTEGIDOS</text><path d="M36 101h48l-4 10H40Z" fill="#ECA151"/><text x="60" y="108.5" text-anchor="middle" style="font-family:Manrope,Segoe UI,sans-serif;font-size:6px;font-weight:700;letter-spacing:0.3px" fill="#0B1730">LEI 13.709/2018</text></svg></span><b>Dados protegidos</b><small>Conforme a LGPD</small></a>\n    <div class="selo-m"><span class="medalha"><svg viewBox="0 0 120 120" role="img" aria-label="Atendimento online para todo o Brasil"><defs><path id="arco" d="M60 60m-40 0a40 40 0 1 1 80 0a40 40 0 1 1-80 0"/></defs><circle cx="60" cy="60" r="52" fill="#ECA151"/><circle cx="60" cy="60" r="47" fill="#14284B"/>\n<text style="font-family:Manrope,Segoe UI,sans-serif;font-size:8px;font-weight:700;letter-spacing:1.1px" fill="#ECA151"><textPath href="#arco" startOffset="0" textLength="246" lengthAdjust="spacing">ATENDIMENTO ONLINE · TODO O BRASIL ·</textPath></text>\n<circle cx="60" cy="60" r="26" fill="none" stroke="#fff" stroke-width="2"/><path d="M34 60h52M60 34c8 8 8 44 0 52M60 34c-8 8-8 44 0 52" fill="none" stroke="#fff" stroke-width="1.6"/></svg></span><b>Atendimento online</b><small>Para todo o Brasil</small></div>\n  </div>\n  <p class="wrap selos-nota">Selos informativos com dados verificáveis do escritório. Não representam prêmios ou rankings de terceiros.</p>\n</section>'

FOOTER = '''<footer class="base">
  <div class="wrap">
    <div class="grid">
      <div>
        <img src="/assets/logo-branca.png" alt="Ferreira Bandeira Advocacia" width="230" height="37" loading="lazy">
        <p style="margin:0;max-width:26em">Maurício Barreto de Ferreira Bandeira, advogado inscrito na OAB/PR sob o nº 88.257.</p>
        <p style="margin:12px 0 0">Atendimento online para todo o Brasil, sem necessidade de hora marcada, e presencial em Curitiba e São José dos Pinhais, com agendamento.</p>
      </div>
      <div>
        <h4>Direito de Família</h4>
        <ul><li><a href="/divorcio/">Divórcio</a></li><li><a href="/pensao-alimenticia/">Pensão alimentícia</a></li><li><a href="/guarda-de-filhos/">Guarda de filhos</a></li><li><a href="/uniao-estavel/">União estável</a></li><li><a href="/partilha-de-bens/">Partilha de bens</a></li><li><a href="/execucao-de-alimentos/">Execução de alimentos</a></li></ul>
      </div>
      <div>
        <h4>Outras áreas</h4>
        <ul><li><a href="/direito-imobiliario/">Direito Imobiliário</a></li><li><a href="/usucapiao/">Usucapião</a></li><li><a href="/condominios/">Condomínios</a></li><li><a href="/execucoes/">Execuções</a></li><li><a href="/artigos/">Artigos</a></li><li><a href="/advogado-de-familia-curitiba/">Advogado de Família em Curitiba</a></li><li><a href="/advogado-sao-jose-dos-pinhais/">Advogado em São José dos Pinhais</a></li><li><a href="/advogado-online/">Advogado online para todo o Brasil</a></li></ul>
      </div>
      <div>
        <h4>Contato</h4>
        <ul><li><a class="wa-link" href="https://wa.me/5541988107330" target="_blank" rel="noopener">WhatsApp (41) 98810-7330</a></li><li><a href="tel:+5541988107330">Ligar: (41) 98810-7330</a></li><li><a href="mailto:mbandeira.adv@gmail.com">mbandeira.adv@gmail.com</a></li><li>Seg. a sex., das 9h às 18h</li><li><a href="/politica-de-privacidade/">Política de privacidade</a></li><li><a href="https://www.instagram.com/advocacia.ferreirabandeira/" target="_blank" rel="noopener">Instagram</a> · <a href="https://www.facebook.com/profile.php?id=61596071926872" target="_blank" rel="noopener">Facebook</a> · <a href="https://www.linkedin.com/in/mauriciobandeira-adv/" target="_blank" rel="noopener">LinkedIn</a></li><li><a href="https://g.page/r/CWSIjDpMiESFEBI/review" target="_blank" rel="noopener">Avalie o escritório no Google</a></li><li><a href="#" data-cookies>Preferências de cookies</a></li></ul>
      </div>
    </div>
    <div class="legal">
      <span>Conteúdo de caráter exclusivamente informativo, em conformidade com o Código de Ética e Disciplina da OAB e o Provimento 205/2021 do Conselho Federal. As informações publicadas não substituem a consulta a um advogado sobre o caso concreto.</span>
      <span>© 2026 Ferreira Bandeira Advocacia · <a href="https://cna.oab.org.br/" target="_blank" rel="noopener">OAB/PR 88.257</a></span>
    </div>
  </div>
</footer>'''

ORG = {"@type": "LegalService", "@id": SITE + "/#escritorio", "name": "Ferreira Bandeira Advocacia",
       "url": SITE + "/", "telephone": "+55-41-98810-7330", "email": "mbandeira.adv@gmail.com",
       "image": SITE + "/compartilhar.png", "logo": SITE + "/assets/logo-cor.png",
       "sameAs": ["https://www.instagram.com/advocacia.ferreirabandeira/", "https://www.facebook.com/profile.php?id=61596071926872", "https://www.linkedin.com/in/mauriciobandeira-adv/"],
       "areaServed": [{"@type": "City", "name": "São José dos Pinhais"}, {"@type": "City", "name": "Curitiba"}, {"@type": "Country", "name": "Brasil"}],
       "address": {"@type": "PostalAddress", "addressLocality": "São José dos Pinhais", "addressRegion": "PR", "addressCountry": "BR"},
       "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "18:00"}],
       "founder": {"@type": "Person", "name": "Maurício Barreto de Ferreira Bandeira", "jobTitle": "Advogado", "identifier": "OAB/PR 88.257"},
       "knowsAbout": ["Direito de Família", "Divórcio", "Pensão alimentícia", "Guarda de filhos", "União estável", "Direito Imobiliário", "Usucapião", "Direito Condominial", "Execuções"]}


def data_br(iso):
    a, m, d = iso.split('-')
    return f'{int(d)} {MESES[int(m) - 1]} {a}'


def esc(s):
    return html.escape(s, quote=True)


def head(titulo, desc, url, schemas, extra=''):
    ld = json.dumps({"@context": "https://schema.org", "@graph": schemas}, ensure_ascii=False)
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="apple-touch-icon" href="/favicon.png">
<meta name="theme-color" content="#0B1730">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Ferreira Bandeira Advocacia">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}/compartilhar.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Roboto+Slab:wght@400;500;600;700&family=Manrope:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/assets/site.css?v={V}">
<script type="application/ld+json">{ld}</script>
{extra}</head>
<body class="interna">
'''


def header_interno():
    h = HEADER.replace('href="#', 'href="/#').replace('class="top" id="topo"', 'class="top solid fixo" id="topo"')
    h = re.sub(r'<span class="logo3d" id="logo3d">(<img[^>]*>)</span>', r'\1', h)
    return h.replace('href="/#inicio"', 'href="/"')


def rodape():
    return SELOS + '\n' + FOOTER + '\n' + WAFLOAT + f'\n<script src="/assets/site.js?v={V}" defer></script>\n</body>\n</html>\n'


FOTO_BASE = 'https://images.unsplash.com/'
FOTOS = {  # fotos de licença livre (Unsplash License)
    'Família': 'photo-1529518152792-d08317b26e22',
    'Imobiliário': 'photo-1560518883-ce09059eeffa',
    'Direito Imobiliário': 'photo-1560518883-ce09059eeffa',
    'Condomínios': 'photo-1545324418-cc1a3fa10c00',
    'Execuções': 'photo-1450101499163-c8848c66ca85',
    'Direito Civil': 'photo-1589391886645-d51941baf7fb',
}


def foto(chave, w=1600, h=700):
    return f"{FOTO_BASE}{FOTOS.get(chave, FOTOS['Direito Civil'])}?auto=format&fit=crop&w={w}&h={h}&q=60"


def hero_foto(chave):
    return f' style="--foto:url(\'{foto(chave)}\')"'


def crumbs(itens):
    parts = []
    for nome, url in itens:
        parts.append(f'<a href="{url}">{esc(nome)}</a>' if url else f'<span aria-current="page">{esc(nome)}</span>')
    return '<nav class="crumbs" aria-label="Caminho">' + '<span class="sep">›</span>'.join(parts) + '</nav>'


def bc_schema(itens):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + (u or '')} for i, (n, u) in enumerate(itens) if u or i == len(itens) - 1]}


def lateral(assunto):
    return f'''<aside class="lado">
  <div class="lado-card">
    <div class="eyebrow">Atendimento</div>
    <h3>Fale sobre o seu caso</h3>
    <p>Atendimento pessoal pelo advogado: online, sem necessidade de hora marcada, ou no escritório, com agendamento.</p>
    <a class="btn btn-wa wa-link" href="https://wa.me/5541988107330" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Z"/></svg>Conversar no WhatsApp</a>
    <a class="btn btn-navy" href="#contato" data-assunto="{esc(assunto)}">Enviar mensagem</a>
    <ul class="lado-info"><li><b>Horário</b> Seg. a sex., 9h às 18h</li><li><b>Telefone</b> <a href="tel:+5541988107330">(41) 98810-7330</a></li><li><b>Advogado</b> Maurício Bandeira · OAB/PR 88.257</li></ul>
  </div>
</aside>'''


def faq_html(faq):
    return '<div class="faq">' + ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq) + '</div>'


ASSUNTO_FORM = {'Família': 'Família', 'Imobiliário': 'Direito Imobiliário', 'Condomínios': 'Condomínio', 'Execuções': 'Execução ou cobrança'}


def cta_box(tema=None):
    if tema and not tema.startswith(('Direito', 'Advogado')):
        tema_txt = tema[:1].lower() + tema[1:]
    else:
        tema_txt = tema
    pergunta = f'Ficou com dúvida sobre {esc(tema_txt)}?' if tema_txt and not tema_txt.startswith('Advogado') else 'Ficou com alguma dúvida?'
    assunto = ('Dúvida sobre ' + tema_txt) if tema_txt and not tema_txt.startswith('Advogado') else 'Dúvida pelo site'
    return f'''<aside class="cta-box">
  <div class="cta-txt"><b>{pergunta}</b><p>Fale diretamente com o advogado Maurício Bandeira, OAB/PR 88.257, pelo canal que preferir. As conversas são protegidas pelo sigilo profissional.</p></div>
  <div class="cta-acoes"><a class="btn btn-wa wa-link" href="https://wa.me/5541988107330" target="_blank" rel="noopener">WhatsApp</a><a class="btn btn-ghost cta-tel" href="tel:+5541988107330">Ligar (41) 98810-7330</a><a class="btn btn-ghost" href="mailto:mbandeira.adv@gmail.com?subject={esc(assunto).replace(' ', '%20')}">E-mail</a></div>
</aside>'''


ART_SERV = {
    'citacao-em-execucao-o-que-fazer': ['execucoes'],
    'condomino-inadimplente-o-que-o-condominio-pode-fazer': ['condominios'],
    'divorcio-em-cartorio-como-funciona': ['divorcio', 'partilha-de-bens'],
    'pensao-alimenticia-ate-quando-e-atraso': ['pensao-alimenticia', 'execucao-de-alimentos'],
    'usucapiao-prazos-para-regularizar-imovel': ['usucapiao', 'direito-imobiliario'],
    'como-pedir-pensao-alimenticia': ['pensao-alimenticia', 'execucao-de-alimentos'],
    'guarda-compartilhada-como-funciona': ['guarda-de-filhos'],
    'uniao-estavel-ou-casamento-diferencas': ['uniao-estavel', 'partilha-de-bens'],
    'alienacao-parental-o-que-e-e-o-que-fazer': ['guarda-de-filhos'],
    'distrato-imovel-na-planta-quanto-recebo-de-volta': ['direito-imobiliario'],
    'inventario-em-cartorio-quando-pode': ['partilha-de-bens', 'direito-de-familia'],
    'existe-tabela-de-pensao-alimenticia-30-por-cento': ['pensao-alimenticia', 'execucao-de-alimentos'],
}
HUB_AREA = {'direito-de-familia': 'Família', 'advogado-de-familia-curitiba': 'Família', 'direito-imobiliario': 'Direito Imobiliário', 'condominios': 'Condomínios', 'execucoes': 'Execuções'}
ARTS = []


def artigos_do_servico(slug):
    diretos = [a for a in ARTS if slug in ART_SERV.get(a['slug'], [])]
    area = HUB_AREA.get(slug)
    extra = [a for a in ARTS if area and a['area'] == area and a not in diretos]
    if not diretos and not extra:
        extra = ARTS[:3] if slug in ('advogado-sao-jose-dos-pinhais', 'advogado-online') else []
    return (diretos + extra)[:3]


def pagina_servico(s, todos):
    url = f'{SITE}/{s["slug"]}/'
    itens = [('Início', '/')]
    if s.get('pai'):
        p = next(x for x in todos if x['slug'] == s['pai'])
        itens.append((p.get('curto', p['titulo']), f'/{p["slug"]}/'))
    itens.append((s['titulo'], None))
    if s['grupo'] == 'Atendimento':
        rel = [x for x in todos if x['slug'] in ('direito-de-familia', 'divorcio', 'pensao-alimenticia', 'usucapiao', 'condominios', 'execucoes')]
    else:
        rel = [x for x in todos if x['slug'] != s['slug'] and x['grupo'] == s['grupo'] and x['grupo'] != 'Atendimento' or (x['slug'] == 'direito-de-familia' and s['slug'] != 'direito-de-familia')][:6]
    rel_html = ''.join(f'<a href="/{x["slug"]}/"><b>{esc(x["titulo"])}</b><span>{esc(x["descricao"][:90].rsplit(" ", 1)[0])}…</span></a>' for x in rel)
    arts_rel = artigos_do_servico(s['slug'])
    bloco_artigos = (f'''<section class="band">
    <div class="wrap">
      <div class="eyebrow">Para entender melhor</div>
      <h2 class="sec-title" style="font-size:clamp(24px,3vw,32px)">Artigos sobre o tema</h2>
      <div class="posts">{''.join(card_artigo(a) for a in arts_rel)}</div>
    </div>
  </section>''') if arts_rel else ''
    schemas = [ORG,
               {"@type": "Service", "name": s['titulo'], "serviceType": s['titulo'], "provider": {"@id": SITE + "/#escritorio"}, "areaServed": [{"@type": "City", "name": "Curitiba"}, {"@type": "City", "name": "São José dos Pinhais"}, {"@type": "Country", "name": "Brasil"}], "url": url, "description": s['descricao']},
               {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in s['faq']]},
               bc_schema([(n, u if u else f'/{s["slug"]}/') for n, u in itens])]
    corpo = f'''{header_interno()}
<main id="inicio">
  <section class="pg-hero com-foto"{hero_foto(s['grupo'])}>
    <div class="wrap">
      {crumbs(itens)}
      <div class="eyebrow">{esc(s['grupo'] if s['grupo'] != 'Família' else 'Direito de Família')}</div>
      <h1>{esc(s['titulo'])}</h1>
      <p class="pg-lead">{esc(s['lead'])}</p>
      <div class="ctas"><a class="btn btn-solid" href="#contato" data-assunto="{esc(ASSUNTO_FORM.get(s['grupo'], 'Outro assunto cível'))}">Agendar atendimento</a><a class="btn btn-ghost wa-link" href="https://wa.me/5541988107330" target="_blank" rel="noopener">Conversar no WhatsApp</a></div>
    </div>
  </section>
  <section class="band pg-corpo">
    <div class="wrap pg-grid">
      <article class="prosa">
        {s['corpo'].strip()}
        <h2>Perguntas frequentes</h2>
        {faq_html(s['faq'])}
        <p class="aviso-info">Conteúdo informativo. Cada caso tem particularidades que precisam ser analisadas por um advogado.</p>
        {cta_box(s['titulo'])}
      </article>
      {lateral(ASSUNTO_FORM.get(s['grupo'], 'Outro assunto cível'))}
    </div>
  </section>
  <section class="band relacionados">
    <div class="wrap">
      <div class="eyebrow">Veja também</div>
      <h2 class="sec-title" style="font-size:clamp(24px,3vw,32px)">Outros serviços</h2>
      <div class="rel-grid">{rel_html}</div>
    </div>
  </section>
  {bloco_artigos}
  {CONTATO}
</main>
'''
    return head(s['seo_titulo'] + ' | Ferreira Bandeira Advocacia', s['descricao'], url, schemas) + corpo + rodape()


def card_artigo(a):
    return f'''        <article class="post" data-area="{esc(a['area'])}">
          <a class="thumb" href="/artigos/{a['slug']}/" aria-hidden="true" tabindex="-1"><span class="tag"><small>Artigo</small>{esc(a['area'])}</span></a>
          <div class="post-body">
            <div class="meta">{esc(a['area'])} · <time datetime="{a['data']}">{data_br(a['data'])}</time></div>
            <h3><a href="/artigos/{a['slug']}/">{a['titulo']}</a></h3>
            <p class="resumo">{a['resumo']}</p>
            <a class="ler" href="/artigos/{a['slug']}/">Continue lendo →</a>
          </div>
        </article>'''


def pagina_artigo(a, outros):
    url = f'{SITE}/artigos/{a["slug"]}/'
    titulo_txt = re.sub('<[^>]+>', '', a['titulo'])
    itens = [('Início', '/'), ('Artigos', '/artigos/'), (titulo_txt, None)]
    serv = [x for x in SERVICOS if x['slug'] in ART_SERV.get(a['slug'], [])]
    area_link = f"/{serv[0]['slug']}/" if serv else AREA_LINK.get(a['area'], '/#areas')
    area_nome = serv[0]['titulo'] if serv else a['area']
    outros = sorted(outros, key=lambda o: (o['area'] != a['area'],))
    schemas = [ORG,
               {"@type": "BlogPosting", "headline": titulo_txt, "description": a['resumo'], "datePublished": a['data'], "dateModified": a['data'],
                "inLanguage": "pt-BR", "mainEntityOfPage": url, "image": SITE + "/compartilhar.png",
                "author": {"@type": "Person", "name": "Maurício Barreto de Ferreira Bandeira", "jobTitle": "Advogado, OAB/PR 88.257"},
                "publisher": {"@id": SITE + "/#escritorio"}},
               bc_schema([('Início', '/'), ('Artigos', '/artigos/'), (titulo_txt, f'/artigos/{a["slug"]}/')])]
    mais = ''.join(card_artigo(o) for o in outros[:3])
    corpo = f'''{header_interno()}
<main id="inicio">
  <section class="pg-hero pg-hero-art com-foto"{hero_foto(a['area'])}>
    <div class="wrap">
      {crumbs(itens)}
      <div class="eyebrow">{esc(a['area'])} · <time datetime="{a['data']}">{data_br(a['data'])}</time></div>
      <h1>{a['titulo']}</h1>
      <p class="pg-lead">{a['resumo']}</p>
      <p class="autor">Por <b>Maurício Barreto de Ferreira Bandeira</b>, advogado, OAB/PR 88.257</p>
    </div>
  </section>
  <section class="band pg-corpo">
    <div class="wrap pg-grid">
      <article class="prosa artigo">
        {a['corpo']}
        <p class="aviso-info">Este artigo tem caráter exclusivamente informativo e não substitui a análise do caso concreto por um advogado. Saiba mais em <a href="{area_link}">{esc(area_nome)}</a>.</p>
        {cta_box(area_nome)}
      </article>
      {lateral(ASSUNTO_FORM.get(a['area'], 'Outro assunto cível'))}
    </div>
  </section>
  <section class="band relacionados">
    <div class="wrap">
      <div class="eyebrow">Continue lendo</div>
      <h2 class="sec-title" style="font-size:clamp(24px,3vw,32px)">Outros artigos</h2>
      <div class="posts">{mais}</div>
    </div>
  </section>
  {CONTATO}
</main>
'''
    return head(titulo_txt + ' | Ferreira Bandeira Advocacia', re.sub('<[^>]+>', '', a['resumo']), url, schemas) + corpo + rodape()


def pagina_indice(arts):
    url = f'{SITE}/artigos/'
    itens = [('Início', '/'), ('Artigos', None)]
    cards = '\n'.join(card_artigo(a) for a in arts)
    corpo = f'''{header_interno()}
<main id="inicio">
  <section class="pg-hero com-foto"{hero_foto('Direito Civil')}>
    <div class="wrap">
      {crumbs(itens)}
      <div class="eyebrow">Conteúdo informativo</div>
      <h1>Artigos</h1>
      <p class="pg-lead">Respostas claras às dúvidas jurídicas mais buscadas sobre família, imóveis, condomínios, execuções e direito civil. Novos artigos toda semana.</p>
    </div>
  </section>
  <section class="band">
    <div class="wrap"><div class="posts">
{cards}
    </div></div>
  </section>
  {CONTATO}
</main>
'''
    return head('Artigos jurídicos | Ferreira Bandeira Advocacia', 'Artigos informativos sobre Direito de Família, Imobiliário, Condomínios e Execuções, escritos pelo advogado Maurício Bandeira, OAB/PR 88.257.', url, [ORG, bc_schema([('Início', '/'), ('Artigos', '/artigos/')])]) + corpo + rodape()


PRIVACIDADE = '<p class="aviso-info">Última atualização: 18 de novembro de 2026.</p>\n<p>Esta política explica, de forma clara, como este site trata dados pessoais, em cumprimento à Lei Geral de Proteção de Dados (Lei 13.709/2018), ao Marco Civil da Internet (Lei 12.965/2014) e às orientações da Autoridade Nacional de Proteção de Dados (ANPD).</p>\n<h2>1. Quem é o responsável pelos dados</h2>\n<p>O controlador dos dados é o advogado <strong>Maurício Barreto de Ferreira Bandeira</strong>, OAB/PR 88.257 (Ferreira Bandeira Advocacia), com atuação em São José dos Pinhais e Curitiba (PR).</p>\n<p><strong>Encarregado pelo tratamento de dados (canal de atendimento ao titular):</strong> o próprio advogado, pelo e-mail <a href="mailto:mbandeira.adv@gmail.com">mbandeira.adv@gmail.com</a> ou pelo telefone (41) 98810-7330.</p>\n<h2>2. Quais dados são tratados</h2>\n<ul>\n<li><strong>Dados que você informa no formulário de contato:</strong> nome, WhatsApp, e-mail, cidade, assunto, preferência de atendimento e o relato que escrever.</li>\n<li><strong>Dados enviados pelo WhatsApp ou por e-mail:</strong> o que você decidir compartilhar na conversa.</li>\n<li><strong>Dados técnicos de navegação:</strong> endereço IP, tipo de navegador e páginas acessadas, registrados automaticamente pelos servidores que hospedam o site e pelos serviços que entregam fontes, imagens e scripts.</li>\n<li><strong>Estatísticas de visita (somente se você autorizar):</strong> páginas visitadas, tempo de leitura, origem da visita (Google, redes sociais, link direto), cidade e região aproximadas, tipo de aparelho e cliques nos botões de contato. Esses dados são medidos pelo Google Analytics de forma agregada e não identificam você pelo nome.</li>\n</ul>\n<p>Recomendamos que o primeiro contato traga apenas um resumo da situação. Informações sobre saúde, dados de crianças e documentos devem ser enviados somente depois do primeiro atendimento, pelo canal combinado com o advogado.</p>\n<h2>3. Para que os dados são usados e com qual base legal</h2>\n<table>\n<thead><tr><th>Finalidade</th><th>Base legal (LGPD)</th></tr></thead>\n<tbody>\n<tr><td>Responder ao seu contato, agendar o atendimento e fazer a análise preliminar do caso</td><td>Procedimentos preliminares a contrato, a pedido do titular (art. 7º, V)</td></tr>\n<tr><td>Prestar os serviços jurídicos contratados</td><td>Execução de contrato (art. 7º, V) e exercício regular de direitos (art. 7º, VI)</td></tr>\n<tr><td>Cumprir deveres legais e éticos da advocacia, como guarda de documentos e prestação de contas</td><td>Cumprimento de obrigação legal ou regulatória (art. 7º, II)</td></tr>\n<tr><td>Manter o site seguro e funcionando</td><td>Legítimo interesse (art. 7º, IX)</td></tr>\n<tr><td>Medir as visitas ao site para melhorar o conteúdo (Google Analytics) e, se autorizado, estimar dados agregados de público</td><td>Consentimento (art. 7º, I), que pode ser revogado a qualquer momento</td></tr>\n</tbody>\n</table>\n<p>Dados sensíveis eventualmente informados, como dados de saúde, são tratados apenas para o exercício regular de direitos em processo judicial ou administrativo (art. 11, II, "d"). Dados de crianças e adolescentes mencionados em casos de família são tratados no seu melhor interesse (art. 14).</p>\n<h2>4. Sigilo profissional</h2>\n<p>Tudo o que for relatado ao advogado está protegido pelo sigilo profissional, nos termos do Estatuto da Advocacia (Lei 8.906/1994, art. 7º, II) e do Código de Ética e Disciplina da OAB.</p>\n<h2>5. Com quem os dados podem ser compartilhados</h2>\n<p>Os dados não são vendidos nem cedidos para fins comerciais. Para o site funcionar, alguns serviços de tecnologia atuam como operadores ou fornecedores:</p>\n<ul>\n<li><strong>Google</strong> (Gmail e Google Apps Script): recebe as mensagens do formulário e as entrega ao e-mail do advogado. O Google Fonts fornece as fontes do site. O <strong>Google Analytics</strong> mede as visitas, apenas de quem autoriza cookies de estatística.</li>\n<li><strong>GitHub</strong> (GitHub Pages): hospedagem do site.</li>\n<li><strong>Meta</strong> (WhatsApp): quando você escolhe conversar pelo WhatsApp.</li>\n<li><strong>Unsplash</strong> e <strong>jsDelivr</strong>: entregam imagens ilustrativas e a biblioteca da animação do logotipo.</li>\n<li><strong>Autoridades públicas</strong>: somente quando houver obrigação legal ou ordem judicial.</li>\n</ul>\n<h2>6. Transferência internacional</h2>\n<p>Alguns desses fornecedores armazenam dados em servidores fora do Brasil. A transferência ocorre para viabilizar o serviço solicitado por você, com as garantias contratuais adotadas por esses provedores, conforme o art. 33 da LGPD.</p>\n<h2>7. Por quanto tempo os dados são guardados</h2>\n<ul>\n<li><strong>Contatos que não resultarem em contratação:</strong> até 12 meses após o último contato, e depois são excluídos.</li>\n<li><strong>Clientes:</strong> pelo tempo da prestação do serviço e, depois, pelo prazo necessário para cumprir obrigações legais e para a defesa em eventual processo, observados os prazos de prescrição.</li>\n<li><strong>Registro da sua escolha sobre cookies:</strong> 12 meses, quando a escolha é solicitada novamente.</li>\n</ul>\n<h2>8. Seus direitos</h2>\n<p>Você pode, a qualquer momento e gratuitamente (art. 18 da LGPD):</p>\n<ul>\n<li>confirmar se tratamos seus dados e acessá-los;</li>\n<li>corrigir dados incompletos, inexatos ou desatualizados;</li>\n<li>pedir a anonimização, o bloqueio ou a eliminação de dados desnecessários ou tratados em desconformidade com a lei;</li>\n<li>pedir a portabilidade dos dados;</li>\n<li>saber com quem seus dados foram compartilhados;</li>\n<li>revogar o consentimento e pedir a eliminação dos dados tratados com base nele;</li>\n<li>opor-se a tratamento feito em desacordo com a lei.</li>\n</ul>\n<p>Para exercer esses direitos, escreva para <a href="mailto:mbandeira.adv@gmail.com">mbandeira.adv@gmail.com</a>. A resposta é enviada em até 15 dias. Você também pode apresentar reclamação à ANPD pelo site <a href="https://www.gov.br/anpd" target="_blank" rel="noopener">gov.br/anpd</a>.</p>\n<p>Alguns dados podem ser mantidos mesmo após um pedido de eliminação, quando a lei exigir sua guarda ou quando forem necessários à defesa em processo (art. 16 da LGPD).</p>\n<h2>9. Segurança</h2>\n<p>O site usa conexão criptografada (HTTPS). O acesso às mensagens é restrito ao advogado, e as contas usadas são protegidas por senha. Em caso de incidente de segurança que possa causar risco ou dano relevante, os titulares e a ANPD serão comunicados, conforme o art. 48 da LGPD.</p>\n<h2 id="cookies">10. Cookies e tecnologias semelhantes</h2>\n<p>Cookies são pequenos arquivos que um site grava no seu navegador. <strong>Somente o armazenamento necessário é ativado automaticamente.</strong> O Google Analytics só é carregado se você autorizar a categoria Estatísticas; sem essa autorização, nenhum dado de navegação é enviado a ele.</p>\n<table>\n<thead><tr><th>Categoria</th><th>O que faz</th><th>Uso no site</th><th>Duração</th></tr></thead>\n<tbody>\n<tr><td>Necessários</td><td>Guardar a sua escolha sobre cookies (armazenamento local <code>fb_consentimento</code>)</td><td>Sim, sempre ativo</td><td>12 meses</td></tr>\n<tr><td>Necessários</td><td>Lembrar que você fechou o convite para avaliar o escritório no Google, para não exibi-lo de novo (armazenamento local <code>fb_avaliacao_fechada</code>)</td><td>Sim, só se você fechar o convite</td><td>30 dias</td></tr>\n<tr><td>Estatísticas</td><td>Google Analytics 4: contar visitas, páginas lidas, origem do acesso, região aproximada e cliques nos botões de contato (cookies <code>_ga</code> e <code>_ga_*</code>, do Google)</td><td>Somente com o seu consentimento</td><td>Até 2 anos</td></tr>\n<tr><td>Marketing</td><td>Permitir que o Google associe a visita a dados agregados de público, como faixa etária e interesses (Google Signals), e meça anúncios. O site não exibe anúncios.</td><td>Somente com o seu consentimento, junto com Estatísticas</td><td>Até 2 anos</td></tr>\n</tbody>\n</table>\n<p>Os dados do Google Analytics são guardados pelo Google por até 14 meses e podem ser armazenados fora do Brasil (art. 33 da LGPD). Ao carregar fontes, imagens e scripts de terceiros (Google Fonts, Unsplash e jsDelivr), o seu navegador informa o endereço IP a esses serviços, necessário para entregar os arquivos. Esses serviços têm políticas de privacidade próprias.</p>\n<p>Você pode rever sua escolha a qualquer momento pelo link <a href="#" data-cookies>Preferências de cookies</a>, no rodapé de todas as páginas, ou apagar os dados do site nas configurações do seu navegador.</p>\n<h2>11. Alterações desta política</h2>\n<p>Esta política pode ser atualizada para refletir mudanças na lei ou no funcionamento do site. A data da última atualização aparece no início da página.</p>\n'


def pagina_privacidade():
    url = f'{SITE}/politica-de-privacidade/'
    itens = [('Início', '/'), ('Política de privacidade', None)]
    corpo = f'''{header_interno()}
<main id="inicio">
  <section class="pg-hero com-foto"{hero_foto('Direito Civil')}>
    <div class="wrap">
      {crumbs(itens)}
      <div class="eyebrow">LGPD</div>
      <h1>Política de privacidade</h1>
      <p class="pg-lead">Como este site trata dados pessoais e usa cookies, conforme a LGPD.</p>
    </div>
  </section>
  <section class="band pg-corpo"><div class="wrap"><article class="prosa" style="max-width:46em">{PRIVACIDADE}</article></div></section>
</main>
'''
    return head('Política de privacidade | Ferreira Bandeira Advocacia', 'Política de privacidade e proteção de dados do site Ferreira Bandeira Advocacia, conforme a LGPD.', url, [ORG]) + corpo + rodape()


def grava(rel, conteudo):
    p = os.path.join(RAIZ, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(conteudo)


def main():
    arts = [json.load(open(f, encoding='utf-8')) for f in glob.glob(os.path.join(RAIZ, 'conteudo', 'artigos', '*.json'))]
    arts.sort(key=lambda a: (a['data'], a['slug']), reverse=True)
    ARTS[:] = arts
    # página inicial
    home = TPL.replace('{{V}}', V).replace('{{ARTIGOS_HOME}}', '\n'.join(card_artigo(a) for a in arts[:6]))
    home = home.replace('\n  <section class="band familia"', '\n' + SELOS + '\n\n  <section class="band familia"', 1)
    i = home.index('<footer class="base">'); j = home.index('</footer>', i) + 9
    home = home[:i] + FOOTER + home[j:]
    home = home.replace('</div>\n    </div>\n  </section>\n\n  <section class="band" style="background:var(--mist)" id="duvidas"',
                        '</div>\n      <div class="cta-row"><a class="btn btn-outline" href="/artigos/">Ver todos os artigos</a></div>\n    </div>\n  </section>\n\n  <section class="band" style="background:var(--mist)" id="duvidas"', 1)
    grava('index.html', home)
    for s in SERVICOS:
        grava(f'{s["slug"]}/index.html', pagina_servico(s, SERVICOS))
    for a in arts:
        grava(f'artigos/{a["slug"]}/index.html', pagina_artigo(a, [o for o in arts if o['slug'] != a['slug']]))
    grava('artigos/index.html', pagina_indice(arts))
    grava('politica-de-privacidade/index.html', pagina_privacidade())
    hoje = datetime.date.today().isoformat()
    urls = [('/', hoje, '1.0')] + [(f'/{s["slug"]}/', hoje, '0.9' if s['grupo'] == 'Família' else '0.8') for s in SERVICOS] + \
           [('/artigos/', arts[0]['data'] if arts else hoje, '0.7')] + [(f'/artigos/{a["slug"]}/', a['data'], '0.6') for a in arts] + \
           [('/politica-de-privacidade/', hoje, '0.2')]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
         ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod><priority>{p}</priority></url>\n' for u, d, p in urls) + '</urlset>\n'
    grava('sitemap.xml', sm)
    print(f'{len(SERVICOS)} serviços, {len(arts)} artigos, {len(urls)} URLs no sitemap')


if __name__ == '__main__':
    main()
