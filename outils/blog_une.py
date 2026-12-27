#!/usr/bin/env python3
"""Met la page /blog en page « une de magazine » : feuilles de style, classe du corps et tailles d'images.
Aucun texte, lien, id ni alt n'est modifié ; relançable sans effet. Après : python3 outils/version_assets.py"""
import os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# (rang de la carte, à partir de 1) → largeur réellement affichée ; 0 = toutes les autres
UNE = {1: '(min-width: 1360px) 800px, (min-width: 1000px) 62vw, 100vw', 4: '100vw', 8: '(min-width: 1360px) 710px, (min-width: 1000px) 54vw, 100vw',
       5: '(min-width: 1360px) 490px, (min-width: 1000px) 38vw, (min-width: 700px) 45vw, 120px', 0: '(min-width: 1360px) 390px, (min-width: 1000px) 30vw, (min-width: 700px) 45vw, 120px'}
DEUX_TIERS = '(min-width: 1360px) 700px, (min-width: 1000px) 55vw, 100vw'
PREMIER = {'acheter-sur-plan': DEUX_TIERS, 'qualite-du-neuf': '(min-width: 1360px) 590px, (min-width: 1000px) 46vw, 100vw', 'budget': '140px', 'exterieurs': '100vw',
           'vivre-a-aix': DEUX_TIERS, 'venir-d-ailleurs': DEUX_TIERS}
AUTRES = {'budget': '140px'}

def cartes(bloc, taille):
    n = 0
    def f(m):
        nonlocal n; n += 1
        return re.sub(r'(<img\b[^>]*?\ssizes=")[^"]*"', lambda x: x[1] + taille(n) + '"', m[0], count=1)
    return re.sub(r'<li class="post-card.*?</li>', f, bloc, flags=re.S)

f = f'{R}/blog.html'; s = avant = open(f, encoding='utf-8').read()
s = re.sub(r'<link rel="stylesheet" href="/blog\.css\?v=\w+" />', '<link rel="stylesheet" href="/articles.css?v=00000000" />\n  <link rel="stylesheet" href="/une.css?v=00000000" />', s)
s = s.replace('<body class="blog-page">', '<body class="blog-page mag mag-une">')
s = re.sub(r'<section class="blog-grid".*?</section>', lambda m: cartes(m[0], lambda n: UNE.get(n, UNE[0])), s, flags=re.S)
s = re.sub(r'<section class="blog-rubrique" id="([^"]+)".*?</section>',
           lambda m: cartes(m[0], lambda n: PREMIER[m[1]] if n == 1 else AUTRES.get(m[1], '(min-width: 1360px) 390px, (min-width: 1000px) 30vw, (min-width: 700px) 45vw, 110px')), s, flags=re.S)
# « : » et « ? » ne partent jamais seuls à la ligne, dans les titres comme dans les résumés (les espaces du texte ne changent pas)
s = re.sub(r'<span class="mag-ns">([^<]*)</span>', r'\1', s)
s = re.sub(r'(<span class="blog-nowrap">Aix-en-Provence)( [:?])</span>', r'\1</span>\2', s)
LIE = re.compile(r'« [^\s<>]{1,22}|\d+ \d{3}\b|[^\s<>]{1,22} [:;?!»]')
def lie(b): return re.sub(r'(<[^>]*>)|([^<]+)', lambda m: m[1] or LIE.sub(lambda x: f'<span class="mag-ns">{x[0]}</span>', m[2]), b)
s = re.sub(r'<h3 class="post-card-title">.*?</h3>|<p class="blog-(?:card|mini)-excerpt"[^>]*>.*?</p>|<p class="blog-hero-sub">.*?</p>', lambda m: lie(m[0]), s, flags=re.S)
s = re.sub(r'<span class="blog-nowrap">Aix-en-Provence</span>( [:?])', r'<span class="blog-nowrap">Aix-en-Provence\1</span>', s)
if s != avant: open(f, 'w', encoding='utf-8').write(s)
print('mis à jour' if s != avant else 'inchangé', 'blog.html')
