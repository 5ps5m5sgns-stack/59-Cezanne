#!/usr/bin/env python3
"""Mise en page « magazine » des articles : python3 outils/articles_magazine.py [slug …]   (sans argument : tous ceux de ARTICLES)

Rejouable à volonté (le script commence par retirer ce qu'il avait posé) et sans effet sur le contenu : il n'ajoute que
des classes, des <div>/<section> d'enveloppe (classe « mag-w »), des attributs data-*, et déplace le sommaire et la photo d'ouverture.
Les mots, les titres, leur ordre, les ancres, les liens et les alt ne bougent pas (contrôle : design-outils/contenu.py).

Une page convertie charge /articles.css À LA PLACE de /blog.css. Après ce script : python3 outils/version_assets.py

Réglages d'un article (tout est facultatif sauf « format » et « ouverture ») :
  format      recit | balade | dossier | chiffres | face | cahier
  ouv         typo | cadre | bandeau | moitie | carton | arche | feuille | panneau : ouverture partagée, à la place de celle du format ; miroir=True inverse les côtés
  compo       {id: 'c0-2 l3-3 paires .mag-classe'} : écriture courte de groupes, paires, sortie et chapitres (voir LETTRES)
  variante    classes supplémentaires sur <body> (accent de couleur, côté de la photo…), ex. 'mag-v-ocre'
  ouverture   fragment(s) du nom de fichier de la ou des photos d'ouverture (déplacées dans l'en-tête, seule la 1re est prioritaire)
  sizes       attribut sizes de la photo d'ouverture ;  cadrage : object-position ('50% 40%')
  sommaire    'colonne' (à côté de tout l'article) ou 'tete' (près du chapô, par défaut)
  chapitres   {id du h2: 'classe classe'} : composition du chapitre (voir articles.css)
  reperes     {id du h2: '1902'} : grand chiffre décoratif, toujours une donnée déjà écrite dans le chapitre
  lettrine    id du chapitre, rang du paragraphe (0 = le premier)
  paires      [id…] : chaque h3 et ses paragraphes deviennent une colonne
  ouvre       {id: fragment de photo} : la photo passe en tête du chapitre ;  apres : {fragment: (id, rang du bloc)}
  sortie      [id…] : dans un chapitre à paires, ce qui suit la dernière liste repasse sous les colonnes
  groupes     [(id, premier bloc, dernier bloc, 'classe')] : blocs voisins réunis pour occuper la largeur (rang 0 = premier bloc du chapitre)
              mag-flux = texte courant sur deux colonnes ; mag-duo = deux blocs côte à côte (+ mag-inegal) ; mag-cote = intertitre en face de son texte
  figures     {fragment de photo: 'classe'}
  grands      [(id, 'texte exact')] : chiffre déjà présent dans le texte, composé en grand
  ajouts      [(id du chapitre, rang du bloc, <figure>)] et credits : photo du site reprise avec son alt et son crédit mot pour mot
"""
import re, sys, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def photo(base, alt, l, h, largeurs, sizes, classe, legende=''):
    s = ', '.join([f'{base}-{w}w.webp {w}w' for w in largeurs] + [f'{base}.webp {l}w'])
    return (f'<figure class="post-figure mag-ajout {classe}">\n        <img src="{base}.webp" srcset="{s}" sizes="{sizes}" alt="{alt}" '
            f'width="{l}" height="{h}" loading="lazy" decoding="async" />\n      ' + (f'  <figcaption>{legende}</figcaption>\n      ' if legende else '') + '</figure>')

ARTICLES = {
  'cezanne-lauves-atelier-terrain-des-peintres': dict(
    format='recit', ouverture='sainte-victoire-vue-drone-lauves', sizes='(max-aspect-ratio: 4/3) 130vh, 100vw', cadrage='54% 100%',
    lettrine=('atelier', 1),
    reperes={'atelier': '1902', 'terrain-des-peintres': '2004', 'rendez-vous': '2026'},
    chapitres={'terrain-des-peintres': 'mag-diptyque', 'sainte-victoire': 'mag-tableau', 'rendez-vous': 'mag-lieux', 'parcours': 'mag-route'},
    groupes=[('atelier', 2, 4, 'mag-flux'), ('atelier', 5, 7, 'mag-cote'), ('terrain-des-peintres', 2, 4, 'mag-suite')],
    ajouts=[
      ('sainte-victoire', 0, photo('/ambiance/cezanne-sainte-victoire',
        'Peinture de Paul Cézanne : la montagne Sainte-Victoire au-dessus des toits et des jardins', 1440, 950, (800, 1200),
        '(min-width: 1000px) 56vw, 100vw', 'mag-toile')),
      ('rendez-vous', 99, photo('/articles-img/quartiers-aix-en-provence-ou-acheter/parc-bastide-jas-de-bouffan-allee-platanes',
        "Allée de grands platanes et pelouse dans le parc de la bastide du Jas de Bouffan, à l&#x27;ouest d&#x27;Aix-en-Provence ; un promeneur marche de dos sur le gravier",
        1600, 1067, (800, 1200), '100vw', 'mag-bande')),
    ],
    # Crédit repris mot pour mot de l'article « quartiers-aix-en-provence-ou-acheter »
    credits='<p class="post-credits mag-ajout">Crédits photographiques&nbsp;: parc de la bastide du Jas de Bouffan, par Bjs, licence <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.fr" rel="noopener" target="_blank">CC BY-SA 4.0</a>, <a href="https://commons.wikimedia.org/wiki/File:Aix-Bastide_du_Jas_de_Bouffan-bjs180816-03.jpg" rel="noopener" target="_blank">page Wikimedia Commons</a>.</p>'),

  'vivre-a-aix-en-provence-guide-acheteur': dict(
    format='balade', ouverture='aix-cours-mirabeau', sizes='100vw', cadrage='50% 58%',
    chapitres={'ville': 'mag-releves mag-table-large', 'climat': 'mag-fonce-doux mag-releves mag-suit-3', 'mobilite': 'mag-table-large', 'ecoles': 'mag-suit',
               'nature': 'mag-panorama', 'contreparties': 'mag-deux', 'marches': 'mag-table-large', 'checklist': 'mag-table-large'},
    paires=['climat'], groupes=[('marches', 1, 3, 'mag-vis-a-vis'), ('nature', 2, 4, 'mag-duo mag-inegal')],
    ouvre={'nature': 'sainte-victoire-champ-de-coquelicots'},
    figures={'pavillon-de-vendome': 'mag-gauche', 'place-d-albertas': 'mag-droite', 'champ-de-coquelicots': 'mag-pleine'}),

  'retard-livraison-vefa-recours-penalites': dict(
    format='dossier', ouverture='cadran-solaire-place-richelme-aix', sizes='(min-width: 1000px) 68vw, 100vw', cadrage='50% 12%', sommaire='colonne',
    chapitres={'demarches': 'mag-etapes', 'avant-de-signer': 'mag-controle'}),

  'prix-immobilier-neuf-aix-en-provence': dict(
    format='chiffres', ouverture='aix-cours-mirabeau-vue-aerienne', sizes='(min-width: 1000px) 56vw, 100vw', cadrage='50% 50%',
    chapitres={'en-bref': 'mag-cles', 'methode': 'mag-regles'},
    groupes=[('donnees', 1, 4, 'mag-flux'), ('par-taille', 0, 1, 'mag-cote'), ('par-taille', 6, 7, 'mag-duo'), ('neuf-dvf', 3, 4, 'mag-duo mag-inegal'),
             ('neuf-ecln', 4, 6, 'mag-cote'), ('lire-fourchette', 0, 3, 'mag-cote'), ('luxe', 0, 2, 'mag-cote'), ('methode', 5, 6, 'mag-duo')],
    grands=[('en-bref', '4&nbsp;818&nbsp;€/m²'), ('en-bref', '5&nbsp;433&nbsp;€/m²'), ('en-bref', '5&nbsp;178&nbsp;€/m²')],
    figures={'aix-place-albertas-facade': 'mag-marge', 'aix-toits-sainte-victoire': 'mag-pleine', 'statue-roi-rene': 'mag-large'}),

  'neuf-ou-ancien-aix-en-provence': dict(
    format='face', ouverture=['PV_EXT_Panorama', 'hotel-particulier-quartier-mazarin'], sizes='(min-width: 700px) 50vw, 100vw', cadrage='50% 60%',
    chapitres={'profils': 'mag-verdict', 'charme': 'mag-image', 'prix': 'mag-neutre'}, paires=['energie', 'prix'],
    groupes=[('frais', 1, 3, 'mag-flux'), ('garanties', 1, 2, 'mag-duo mag-camps'), ('travaux', 0, 6, 'mag-cote'), ('delais', 1, 3, 'mag-duo mag-inegal'), ('charme', 3, 4, 'mag-duo')],
    figures={'forum-des-cardeurs': 'mag-pleine'}),

  'duplex-aix-en-provence-ascenseur-prive': dict(
    format='cahier', ouverture='escalier-interieur-platre-clair', sizes='(min-width: 1000px) 42vw, 78vw', cadrage='50% 50%',
    chapitres={'surfaces': 'mag-plan', 'visite': 'mag-fiches-visite'}, paires=['avantages', 'ascenseur', 'visite'], sortie=['visite'],
    groupes=[('definition', 1, 2, 'mag-duo'), ('ascenseur', 2, 4, 'mag-regard'), ('surfaces', 4, 5, 'mag-cote'), ('surfaces', 8, 10, 'mag-duo mag-inegal-g'), ('exterieurs', 2, 3, 'mag-duo mag-inegal')],
    figures={}),

  # ─── Déploiement. « compo » : une composition par chapitre (voir LETTRES), choisie d'après le nombre et la longueur des blocs.
  # Ouvertures (« ouv ») : deux articles voisins sur /blog n'ont jamais la même.

  # Vivre à Aix
  'quartier-des-lauves-aix-en-provence': dict(
    format='recit', ouv='carton', ouverture='insertion-ouest', sizes='100vw', cadrage='50% 40%', reperes={'cezanne': '1902'},
    compo={'situation': 'f1-4 c5-7', 'acces': 'c0-1 paires', 'vie-quotidienne': 'c0-3', 'cezanne': 'i1-3', 'acheter': 'l2-2'}),
  'avenue-paul-cezanne-aix-en-provence': dict(
    format='recit', ouv='moitie', ouverture='insertion-est', sizes='(min-width: 1000px) 50vw, 100vw', cadrage='50% 50%', lettrine=('histoire', 1), reperes={'histoire': '1901'},
    compo={'situation': 'd1-2', 'numeros': 'c0-2 i4-5', 'relief': 'd1-2', 'chemin-des-lauves': 'c0-3', 'confusions': 't1-2', 'vivre': 'l2-2'},
    figures={'sainte-victoire-vue-drone-lauves': 'mag-bande'}),
  'appartement-vue-sainte-victoire-aix-en-provence': dict(
    format='recit', ouv='cadre', ouverture='montagne-sainte-victoire-champ', sizes='(min-width: 1000px) 35rem, 92vw', reperes={'reperes': '1983'}, variante='mag-conseil-l',
    compo={'reperes': 'd1-2', 'vraie-vue': 'paires sortie', 'verifier': 'l2-2', 'cezanne': '.mag-tableau', 'valeur': 'c0-3'},
    ajouts=[('cezanne', 0, photo('/ambiance/cezanne-sainte-victoire',
      'Peinture de Paul Cézanne : la montagne Sainte-Victoire au-dessus des toits et des jardins', 1440, 950, (800, 1200), '(min-width: 1000px) 56vw, 100vw', 'mag-toile'))]),
  'quartiers-aix-en-provence-ou-acheter': dict(
    format='balade', ouv='bandeau', ouverture='rotonde-cours-mirabeau-vue-aerienne', sizes='100vw', cadrage='50% 62%',
    compo={'methode': '.mag-suit', 'profils': '.mag-table-large', 'carte': '.mag-table-large', 'secteurs': '.mag-secteurs paires', 'bati': '.mag-table-large i3-5', 'trajets': '.mag-table-large .mag-fonce-doux',
           'nuisances': '.mag-suit'}),
  'ecoles-colleges-lycees-aix-en-provence': dict(
    format='balade', ouv='moitie', miroir=True, ouverture='fontaine-des-quatre-dauphins-aix-en-provence', sizes='(min-width: 1000px) 50vw, 100vw', cadrage='60% 70%', variante='mag-teinte-brun',
    compo={'secteur': '.mag-table-large P3-5 paires', 'adresse': '.mag-suit', 'etablissements': '.mag-suit', 'indicateurs': '.mag-table-large L2-2 c8-9', 'prive': '.mag-suit', 'international': '.mag-haut d1-2',
           'superieur': '.mag-haut Q1-2', 'transports': '.mag-suit', 'verifications': '.mag-haut l1-1'}),

  # Venir d'ailleurs
  'quitter-paris-pour-aix-en-provence': dict(
    format='balade', ouv='cadre', miroir=True, ouverture='tgv-viaduc-de-l-arc-provence', sizes='(min-width: 1000px) 35rem, 92vw',
    compo={'tgv': '.mag-suit', 'rythme-climat': '.mag-fonce-doux c0-2 t3-4', 'teletravail': '.mag-haut f1-3', 'aix-marseille': '.mag-suit', 'ecoles': '.mag-haut d1-2', 'culture': '.mag-suit',
           'choisir-quartier': '.mag-table-large', 'achat-distance': '.mag-suit'},
    figures={'route-arbres': 'mag-pleine'}),
  'luxury-apartment-aix-en-provence': dict(
    format='balade', ouv='carton', ouverture='hotel-de-caumont', sizes='100vw', cadrage='50% 40%', variante='mag-teinte-brun',
    compo={'what-luxury-means': '.mag-table-large Q3-5 paires', 'areas': '.mag-table-large', 'living': '.mag-panorama f2-6', 'new-build': '.mag-suit', 'practical': '.mag-haut f1-4', 'wary': '.mag-deux'},
    ouvre={'living': 'fontaine-rotonde'}, figures={'fontaine-rotonde': 'mag-pleine', 'bastide-jas-de-bouffan': 'mag-droite'}),
  'acheter-appartement-aix-en-provence-non-resident': dict(
    format='dossier', ouv='typo', ouverture='place-d-albertas-fontaine-aix-en-provence', sizes='(min-width: 1000px) 34rem, 92vw', variante='mag-marge-titre mag-page-pierre mag-filet-fin',
    compo={'procuration': '.mag-haut d1-2', 'fiscalite': '.mag-haut d3-4', 'financement': '.mag-haut L2-2', 'etapes-vefa': '.mag-haut l2-2 d3-4'},
    ajouts=[('etapes-vefa', 99, photo('/Photo%2059%20C%C3%A9zanne/3D%20Exterieur/PV_EXT_Panorama_St-Victoire',
      'Rendu 3D de la résidence 59 Cézanne à Aix-en-Provence : façade en pierre claire, portail et mur de pierre côté avenue', 2400, 1440, (800, 1200, 1600, 2000), '(min-width: 1360px) 1296px, 100vw', 'mag-image',
      'Rendu 3D du programme 59 Cézanne, avenue Paul Cézanne à Aix-en-Provence. Image non contractuelle.'))]),
  'buying-new-build-apartment-aix-en-provence': dict(
    format='dossier', ouv='panneau', ouverture='montagne-sainte-victoire-irises', sizes='(min-width: 1000px) 29rem, 92vw', cadrage='62% 50%', sommaire='colonne', variante='mag-droitier mag-teinte-terre',
    compo={'steps': '', 'protections': '', 'financing': 'l2-2'},
    ajouts=[('financing', 99, photo('/Photo%2059%20C%C3%A9zanne/3D%20Exterieur/PV_EXT_Panorama_St-Victoire',
      '3D render of the 59 Cézanne residence in Aix-en-Provence: pale stone façade, gate and stone wall on the avenue', 2400, 1440, (800, 1200, 1600, 2000), '(min-width: 1360px) 1296px, 100vw', 'mag-image',
      '3D render of the 59 Cézanne programme, avenue Paul Cézanne, Aix-en-Provence. Non-contractual image.'))]),

  # Acheter sur plan
  'acheter-appartement-neuf-aix-en-provence': dict(
    format='dossier', ouv='typo', ouverture='PV_EXT_Panorama', sizes='(min-width: 1000px) 34rem, 92vw', sommaire='colonne',
    compo={'pourquoi-neuf': 'paires sortie', 'etapes': '.mag-etapes', 'cout': 'l2-2', 'quartier': 'l2-2', 'promoteur': 'l2-2'}, figures={'LOGEMENT_04_3D_FB': 'mag-image mag-dessin'},
    ajouts=[('quartier', 99, photo('/articles-img/acheter-appartement-neuf-aix-en-provence/place-richelme-platanes-aix-en-provence',
      'Terrasses de café à l\'ombre des platanes, place Richelme à Aix-en-Provence, devant une longue façade ocre', 1600, 1067, [800, 1200], '(min-width: 1360px) 1296px, 100vw', 'mag-image',
      'La place Richelme, dans le centre ancien d\'Aix-en-Provence. Commerces, marché et ombre à distance de marche&nbsp;: trois critères simples pour choisir un quartier.'))]),
  'vefa-achat-sur-plan-etapes-garanties': dict(
    format='dossier', ouv='cadre', ouverture='PV_JARDIN_V2', sizes='(min-width: 1000px) 35rem, 92vw', variante='mag-marge-titre mag-teinte-terre mag-page-pierre',
    compo={'definition': '.mag-haut d1-2', 'etapes': '.mag-haut c2-5 c6-7 c8-9 c10-13 c14-16', 'garanties': '.mag-haut c2-5 c6-7 i9-10', 'retard': '.mag-haut i1-5', 'points': '.mag-haut l2-2'},
    ajouts=[('definition', 99, photo('/Photo%2059%20C%C3%A9zanne/Axonometrie/Logement%206/LOGEMENT_06_3D_FB',
      'Axonométrie d\'un appartement neuf avec jardin de la résidence 59 Cézanne : séjour, chambre, terrasse, pelouse et oliviers', 2400, 1600, (800, 1200), '(min-width: 1000px) 60rem, 100vw', 'mag-image mag-dessin',
      'Acheter sur plan, c\'est d\'abord savoir lire un plan. Axonométrie d\'un appartement du programme 59 Cézanne, image non contractuelle.'))]),
  'visite-programme-immobilier-neuf-questions': dict(
    format='dossier', ouv='panneau', miroir=True, ouverture='octobre-2026', sizes='(min-width: 1000px) 29rem, 92vw', cadrage='50% 50%', variante='mag-marge-titre mag-questionnaire mag-teinte-olive',
    compo={'preparer': '.mag-haut l2-2', **{k: '.mag-questions' for k in ('exterieurs',)}, 'plans': '.mag-questions .mag-haut l3-3', **{k: '.mag-questions .mag-haut l2-2' for k in ('promoteur', 'notice', 'budget', 'calendrier')}, 'documents': '.mag-haut'},
    figures={'LOGEMENT_04_3D_FB': 'mag-image mag-dessin', 'juillet-2026': 'mag-image'}),
  'personnaliser-appartement-neuf-finitions-travaux-modificatifs': dict(
    format='dossier', ouv='typo', miroir=True, ouverture='parquet-bois-tapis-gris', sizes='(min-width: 1000px) 34rem, 92vw', sommaire='colonne', variante='mag-droitier mag-page-pierre',
    compo={'finitions': '.mag-controle', 'tma': '', 'travaux-reserves': 'l2-2', 'garanties': 'l1-1', 'questions': '.mag-controle'}, figures={'LOGEMENT_08_3D_FB': 'mag-image mag-dessin'}),
  'reception-appartement-neuf-reserves-checklist': dict(
    format='dossier', ouv='moitie', ouverture='cuisine-appartement-neuf-plan-de-travail', sizes='(min-width: 1000px) 50vw, 100vw', cadrage='70% 50%', sommaire='colonne', variante='mag-teinte-olive mag-filet-fin',
    compo={'deroule': '.mag-etapes P3-6', 'outils': 'P1-3', 'reserves': 'l2-2', 'pas-une-reserve': 'l2-2', 'solde': '', 'documents': '.mag-controle'},
    figures={'octobre-2026': 'mag-image'}),
  'garanties-apres-livraison-appartement-neuf': dict(
    format='dossier', ouv='bandeau', ouverture='LOGEMENT_1_B_02', sizes='100vw', cadrage='50% 55%', variante='mag-marge-titre',
    compo={'tableau': '.mag-haut', 'livraison': '', 'apparents': '', 'trois-garanties': '.mag-haut paires', 'dommages-ouvrage': '', 'desordre': '.mag-haut l2-2 i3-4', 'revente': ''},
    figures={'DUPLEX_SEJOUR': 'mag-image'}),
  'lexique-achat-appartement-neuf-vefa-garanties': dict(
    format='dossier', ouv='typo', ouverture='plan-appartement-cuisine-cotes', sizes='(min-width: 1000px) 34rem, 92vw', sommaire='colonne', variante='mag-repertoire mag-teinte-brun mag-page-pierre',
    compo={k: 'paires' for k in ('achat', 'financement', 'livraison', 'normes', 'copropriete')}, figures={'LOGEMENT_1_B_02': 'mag-image'}),

  # Qualité du neuf
  're2020-appartement-neuf-aix-en-provence': dict(
    format='cahier', ouverture='volets-persiennes-platane', sizes='(min-width: 1000px) 42vw, 78vw', cadrage='50% 50%', variante='mag-inverse',
    compo={'re2020': 'c0-1 d3-4', 'chaleur': 'c0-1 P2-5 t6-7', 'appartement': 'c0-1 c2-3 Q4-7 paires', 'dpe': 'l2-2', 'ancien': 'c0-1', 'attestation': 'f1-3 Q4-6', 'questions': ''},
    figures={'volets-bleus-fenetre': '', 'Enscape_2023': ''}),
  'isolation-acoustique-appartement-neuf-nra': dict(
    format='cahier', ouv='cadre', miroir=True, ouverture='CHAMBRE_VUE', sizes='(min-width: 1000px) 35rem, 92vw', variante='mag-page-blanche mag-teinte-olive',
    compo={'reglementation': 'c0-2', 'valeurs': 'l5-5', 'bruit-choc': 'd1-2', 'controle': 'c0-2 L3-3', 'au-dela': 'i3-4', 'visite': 'l2-2'}, figures={'LOGEMENT_1_A_02': 'mag-image'},
    ajouts=[('bruit-choc', 99, photo('/articles-img/isolation-acoustique-appartement-neuf-nra/parquet-batons-rompus',
      'Parquet en bois à bâtons rompus vu de près, aux teintes brunes et dorées, au pied d\'une structure courbe', 1200, 1200, [800], '(min-width: 1360px) 1296px, 100vw', 'mag-image',
      'Sous un parquet comme sous un carrelage, le bruit de choc reçu chez le voisin ne doit pas dépasser 58 dB dans un logement neuf. Photo d\'illustration, hôtel de ville d\'Aarhus (Danemark).'))]),
  'accessibilite-appartement-neuf-ascenseur-pmr': dict(
    format='cahier', ouv='arche', ouverture='DUPLEX_SEJOUR', sizes='(min-width: 1000px) 46rem, 86vw',
    compo={'regles': 'f1-3', 'ascenseur': 'c0-1 c2-3 d5-6', 'accessibles-evolutifs': 'c0-1', 'stationnement': 'd1-2', 'attestation': 'c0-1', 'verifier': 'd3-4'}, figures={'Enscape_2023': 'mag-image'}),
  'climatisation-copropriete-appartement-neuf-autorisation': dict(
    format='dossier', ouv='typo', miroir=True, ouverture='facade-pierre-volets-bleus-provence', sizes='(min-width: 1000px) 34rem, 92vw', cadrage='50% 60%', sommaire='colonne',
    compo={'vote': '.mag-etapes', 'questions': 'l1-1'}, figures={'JARDIN_LOT_8': 'mag-image'}),
  'assurance-appartement-copropriete-neuve-responsabilite-civile-pno': dict(
    format='dossier', ouv='moitie', miroir=True, ouverture='facades-volets-place-d-albertas-aix', sizes='(min-width: 1000px) 50vw, 100vw', cadrage='72% 50%', variante='mag-marge-titre mag-teinte-terre',
    compo={'tableau': '.mag-haut', 'declaration': '.mag-haut l2-2 c3-5', 'irsi': '', 'non-occupant': '', 'neuf': '.mag-haut d1-2', 'questions': '.mag-haut l2-2'}, figures={'LOGEMENT_2_02': 'mag-image'}),

  # Budget
  'frais-de-notaire-neuf-tva-taxe-fonciere': dict(
    format='chiffres', ouv='typo', ouverture='porte-cochere-hotel-particulier-aix', sizes='(min-width: 1000px) 34rem, 92vw',
    compo={'frais-notaire-neuf': 'd1-2 c3-6 c7-8 c9-11 t13-15', 'tva': 'i1-3', 'taxe-fonciere': 'c0-1 L2-2 d3-4', 'taxe-amenagement': 'c0-2', 'autres-couts': 'l2-2 c3-5'}),
  'financer-appartement-neuf-ptz-appels-de-fonds': dict(
    format='chiffres', ouv='panneau', ouverture='porte-ancienne-rue-d-entrecasteaux-aix', sizes='(min-width: 1000px) 29rem, 92vw', cadrage='40% 50%', variante='mag-page-blanche mag-teinte-terre',
    compo={'financement-vefa': 'c0-1 t3-5 d6-7 i8-10', 'questions-banque': '.mag-controle', 'ptz': 'c0-1 l2-2', 'ptz-concerne': 't1-3 f4-6', 'pret-relais': 'c0-1', 'dossier': 'L2-2'}),
  'charges-copropriete-immobilier-neuf': dict(
    format='chiffres', ouverture='jardin-hotel-arlatan', sizes='(min-width: 1000px) 56vw, 100vw', cadrage='50% 60%', variante='mag-inverse mag-teinte-brun mag-conseil-l',
    compo={'couvrent': 'c0-1 c2-5 c6-7', 'estimer': 'c0-1 l3-3 t7-9', 'premiere-annee': 'f1-3', 'fonds-travaux': 'd1-2 L3-3 d4-5', 'equipements': 'Q1-3', 'taxe-fonciere': 'c0-1'},
    figures={'PISCINE-enhanced': 'mag-image'}),
  'acheter-appartement-neuf-a-deux-indivision-sci-couple': dict(
    format='dossier', ouv='cadre', ouverture='rue-cardinale-velos-aix-en-provence', sizes='(min-width: 1000px) 35rem, 92vw', variante='mag-marge-titre mag-filet-fin',
    compo={'statut': '.mag-haut', 'deces': '.mag-haut d1-2', 'neuf': '', 'liste': '.mag-haut l1-1'}, figures={'LOGEMENT_1_A_02': 'mag-image'}),
  'apres-pinel-dispositif-jeanbrun': dict(
    format='chiffres', ouv='panneau', miroir=True, ouverture='hotel-de-ville-tour-horloge-aix-en-provence', sizes='(min-width: 1000px) 29rem, 92vw', cadrage='30% 50%', variante='mag-teinte-olive mag-conseil-l',
    compo={'pinel': 'c0-2', 'jeanbrun': 'f1-3', 'conditions': 'paires', 'montants': 'd1-2 f4-6', 'engagement': 'c0-2 L3-3', 'lmnp': 'c0-2', 'lot': 'l2-2 d3-4', 'aix': 'd1-2', 'evolution': 'c2-5 c6-7'},
    ajouts=[('aix', 99, photo('/articles-img/apres-pinel-dispositif-jeanbrun/cours-mirabeau-fontaine-rotonde-aix',
      'Fontaine de la Rotonde vue du cours Mirabeau à Aix-en-Provence, entre deux rangées de platanes', 1600, 1067, [800, 1200], '100vw', 'mag-bande',
      'La fontaine de la Rotonde, au bout du cours Mirabeau, à Aix-en-Provence.'))]),
  'acheter-aix-residence-secondaire-investissement': dict(
    format='chiffres', ouv='moitie', ouverture='cours-mirabeau-platanes-aix-en-provence', sizes='(min-width: 1000px) 50vw, 100vw', cadrage='62% 50%', variante='mag-page-blanche',
    compo={'residence-principale': 'c0-1', 'residence-secondaire': 'c1-2 c3-5 c6-7 t9-11', 'location-courte': 'c0-1 L2-2', 'investissement': 'c0-1 L2-2', 'copropriete': 'i1-4'},
    ajouts=[('residence-secondaire', 99, photo('/articles-img/acheter-aix-residence-secondaire-investissement/marche-aux-fleurs-place-hotel-de-ville-aix',
      'Marché aux fleurs devant l\'hôtel de ville d\'Aix-en-Provence, avec la tour de l\'Horloge et des platanes en fond', 1600, 1230, [800, 1200], '100vw', 'mag-bande',
      'Le marché aux fleurs, place de l\'Hôtel-de-Ville à Aix-en-Provence. Une résidence secondaire en centre-ville ou à proximité se vit à pied, toute l\'année.'))]),
  'premier-achat-immobilier-aix-en-provence': dict(
    format='dossier', ouv='bandeau', ouverture='aix-toits-sainte-victoire', sizes='100vw', cadrage='50% 60%', sommaire='colonne', variante='mag-droitier mag-teinte-terre',
    compo={'primo': '', 'budget': '', 'aix': '', 'etapes': '.mag-etapes'}, figures={'marche-legumes': 'mag-image'}),

  # Extérieurs et surfaces
  'appartement-de-luxe-aix-en-provence-criteres': dict(
    format='cahier', ouv='arche', ouverture='place-d-albertas-facades-aix-en-provence', sizes='(min-width: 1000px) 46rem, 86vw', variante='mag-page-blanche',
    compo={'emplacement': 'c0-3', 'volumes': 'P1-3', 'exterieurs': 'i1-4', 'execution': 'c0-4', 'confort': 'f1-4', 'securite': 'c0-3', 'communs': 'Q1-4', 'documents': 'c0-1 l2-2 d3-4', 'grille': ''}),
  'appartement-jardin-prive-aix-en-provence': dict(
    format='cahier', ouv='moitie', ouverture='PV_JARDIN_LOGEMENT-04', sizes='(min-width: 1000px) 50vw, 100vw', cadrage='66% 50%', variante='mag-teinte-olive',
    compo={'formules': 'c0-1 L2-2 P3-5', 'droit': 'c0-1', 'surface': 'c0-1 Q2-5', 'vis-a-vis': 'l2-2', 'entretien': 'c0-1 f2-5', 'etancheite': 'c0-3', 'questions': 'l2-2'}),
  'appartement-terrasse-aix-en-provence': dict(
    format='cahier', ouv='cadre', ouverture='balcon-fer-forge-cours-mirabeau-aix', sizes='(min-width: 1000px) 35rem, 92vw', cadrage='50% 64%',
    compo={'surface': 'c0-1 i2-6', 'exposition': 'd1-2 t4-5', 'mistral': 'c0-4', 'intimite': '', 'etancheite': 'f1-3 paires', 'copropriete': 'f1-3 d5-6', 'jardin': 'c0-1', 'visite': '.mag-controle'},
    figures={'toits-aix-en-provence': 'mag-pleine'},
    ajouts=[('jardin', 99, photo('/Photo%2059%20C%C3%A9zanne/3D%20Exterieur/PV_JARDIN_LOGEMENT-04_Panorama_St-Victoire',
      'Rendu 3D d\'une terrasse et d\'un jardin privatif de la résidence 59 Cézanne, avec salon d\'extérieur et haie fleurie', 2400, 1536, (800, 1200, 1600), '(min-width: 1360px) 1296px, 100vw', 'mag-image',
      'Rendu 3D du programme 59 Cézanne, avenue Paul Cézanne à Aix-en-Provence. Image non contractuelle.'))]),
  'appartement-piscine-aix-en-provence': dict(
    format='cahier', ouv='bandeau', ouverture='piscine-chateau-barbentane', sizes='100vw', cadrage='50% 45%', variante='mag-page-blanche',
    compo={'commune-privative': 'd1-2', 'usage': 'c0-3', 'saison': 'c0-1 c5-6', 'charges': 'd1-2 c3-4', 'reglement': 'c0-3', 'securite': 'Q1-4', 'eau': 'd1-2 c3-4', 'secheresse': 'i1-4', 'exposition': 'P1-3', 'checklist': '.mag-controle'},
    figures={'PV_PISCINE_NUIT': 'mag-image'}),
  'maison-ou-appartement-aix-en-provence': dict(
    format='face', ouv='moitie', miroir=True, ouverture='maison-de-village-ocre-volets-verts', sizes='(min-width: 1000px) 50vw, 100vw', cadrage='62% 50%',
    compo={'usage': 'c0-1 L2-2', 'exterieurs': 'i1-3', 'entretien': 'c0-1 L2-2', 'quartiers': 'c0-1', 'intermediaires': '.mag-verdict'},
    ajouts=[('intermediaires', 99, photo('/Photo%2059%20C%C3%A9zanne/3D%20Exterieur/PV_JARDIN_LOGEMENT-04_Panorama_St-Victoire',
      'Rendu 3D d\'une terrasse et d\'un jardin privatif de la résidence 59 Cézanne, avec salon d\'extérieur et haie fleurie', 2400, 1536, (800, 1200, 1600), '(min-width: 1360px) 1296px, 100vw', 'mag-image',
      'Rendu 3D du programme 59 Cézanne, avenue Paul Cézanne à Aix-en-Provence. Image non contractuelle.'))]),
  'appartement-neuf-5-pieces-t5-aix-en-provence': dict(
    format='cahier', ouv='feuille', ouverture='LOGEMENT_08_3D_FB', sizes='(min-width: 1000px) 60vw, 100vw', variante='mag-teinte-terre',
    compo={'definition': 'd1-2', 'rarete': 'c0-1 t2-3', 'surface': 'c0-2', 'budget': 't2-3 d4-5', 'verifier': 'i3-4', 'alternatives': 'c0-1'}, figures={'LOGEMENT_1_A_02': 'mag-image'}),
  'villa-ou-appartement-neuf-aix-en-provence': dict(
    format='face', ouverture=['JARDIN_LOT_8', 'insertion-nord'], sizes='(min-width: 700px) 50vw, 100vw', cadrage='50% 60%',
    compo={'mot': 'c0-2', 'regles-aix': 'l2-2', 'couts': 'c0-2', 'appartement-villa': 'i1-2', 'comparatif': '.mag-neutre'}),
  'aix-ou-marseille-acheter-appartement': dict(
    format='face', ouverture=['aix-hotel-de-ville', 'marseille-frioul'], sizes='(min-width: 700px) 50vw, 100vw', cadrage='50% 50%',
    compo={'en-bref': '.mag-points', 'prix': 'c0-1 t5-6 c7-8', 'arrondissements': 'd4-5', 'limites': 'L1-1', 'emploi': 'f1-3 c4-6', 'climat': 'd1-2', 'cadre-de-vie': 'c0-2', 'etudes': 'c0-1', 'nuisances': 'e1-3', 'profils': '.mag-verdict'},
    figures={'marseille-calanque': 'mag-pleine', 'aix-hotel': ''}),
}

# compo={'chapitre': 'c0-2 l3-3 paires .mag-classe'} : lettre + rangs du premier et du dernier bloc réunis (0 = l'intertitre)
LETTRES = {'c': 'mag-cote', 'f': 'mag-flux', 'd': 'mag-duo', 'i': 'mag-duo mag-inegal', 'g': 'mag-duo mag-inegal-g', 'k': 'mag-duo mag-camps', 'l': 'mag-liste', 'L': 'mag-liste mag-liste-3',
           'P': 'mag-regard2', 'Q': 'mag-regard2 mag-image-g', 't': 'mag-tableau-note', 'e': 'mag-colcles'}
def lit_compo(c):
    c = dict(c, chapitres=dict(c.get('chapitres', {})), groupes=list(c.get('groupes', [])), paires=list(c.get('paires', [])), sortie=list(c.get('sortie', [])))
    for i, r in c.pop('compo', {}).items():
        for x in r.split():
            if x in ('paires', 'sortie'): c[x].append(i)
            elif x[0] == '.': c['chapitres'][i] = (c['chapitres'].get(i, '') + ' ' + x[1:]).strip()
            else: d, f = x[1:].split('-'); c['groupes'].append((i, int(d), int(f), LETTRES[x[0]]))
    if c.get('ouv'): c['variante'] = f'mag-o mag-o-{c["ouv"]}' + (' mag-o-miroir' if c.get('miroir') else '') + (' ' + c['variante'] if c.get('variante') else '')
    return c

VIDES = {'img', 'br', 'hr', 'input', 'link', 'meta', 'source'}
BAL = re.compile(r'<!--.*?-->|<(/?)([a-zA-Z][\w-]*)((?:[^>"\']|"[^"]*"|\'[^\']*\')*)>', re.S)

def blocs(s):
    """Découpe s en éléments de premier niveau (chaînes brutes) ; refuse le texte nu et les balises mal fermées."""
    out, pile, debut, fin = [], [], None, 0
    for m in BAL.finditer(s):
        if m[2] is None:
            if not pile: raise_nu(s[fin:m.start()]); out.append(m[0]); fin = m.end()
            continue
        nom, ferme = m[2].lower(), m[1] == '/'
        if not pile and not ferme: raise_nu(s[fin:m.start()]); debut = m.start()
        if ferme:
            assert pile and pile[-1] == nom, f'balise mal fermée </{nom}> (attendu {pile[-1:]})'
            pile.pop()
        elif not (nom in VIDES or m[3].rstrip().endswith('/')): pile.append(nom)
        if not pile: out.append(s[debut:m.end()]); fin = m.end()
    assert not pile, pile
    raise_nu(s[fin:])
    return out
def raise_nu(t): assert not t.strip(), 'texte hors balise : ' + t.strip()[:80]

def ouvrante(b): return BAL.match(b)
def nom(b): return (ouvrante(b)[2] or '').lower()
def classes(b):
    m = re.search(r'\sclass="([^"]*)"', ouvrante(b)[0]); return m[1].split() if m else []
def ident(b):
    m = re.search(r'\sid="([^"]*)"', ouvrante(b)[0]); return m[1] if m else None
def plus(b, cl):
    """Ajoute des classes à l'élément."""
    if not cl: return b
    t = ouvrante(b)[0]
    n = re.sub(r'\sclass="([^"]*)"', lambda m: f' class="{m[1]} {cl}"', t, count=1) if ' class="' in t else re.sub(r'^<([\w-]+)', rf'<\1 class="{cl}"', t)
    return n + b[len(t):]
def interieur(b):
    t = ouvrante(b)[0]; return b[len(t):b.rfind('</')]

def nettoie(s):
    """Retire tout ce que le script a posé lors d'un passage précédent."""
    s = re.sub(r'\s*<(figure|p) class="[^"]*\bmag-ajout\b[^"]*">.*?</\1>', '', s, flags=re.S)
    while True:                                                 # enveloppes
        m = re.search(r'<(div|section|span) class="mag-(?:w|grand|ns|intitule)\b[^"]*"[^>]*>', s)
        if not m: break
        n, i = 1, m.end()
        for x in re.finditer(rf'<(/?){m[1]}\b[^>]*>', s[i:]):
            n += -1 if x[1] else 1
            if n == 0: s = s[:m.start()] + s[i:i + x.start()] + s[i + x.end():]; break
    s = re.sub(r' data-mag-[a-z]+="[^"]*"', '', s)
    s = re.sub(r'class="([^"]*)"', lambda m: (lambda c: f'class="{" ".join(c)}"' if c else 'data-vide')([x for x in m[1].split() if not x.startswith('mag')]) if 'mag' in m[1] else m[0], s)
    s = re.sub(r'class="(post-figure)\s+"', r'class="\1"', s)
    return s.replace(' data-vide', '')

# La coupe tombe toujours sur une espace : un <span> au milieu d'un mot (« d'Aix-en-Provence, ») serait lu comme deux mots
NS = re.compile(r'59 Cézanne(?: [:;?!»]|[^\s<>])*|(?:« )?[^\s<>]{1,22}(?: [:;?!»])+|« [^\s<>]{1,22}|[^\s<>]*(?:Aix-en-Provence|Sainte-Victoire)[^\s<>]*|(?<![^\s>])(?=[^\s<>]{3,20}(?:&nbsp;[:;?!»])?(?![^\s<]))[^\s<>-]+(?:-[^\s<>-]+)+(?![^\s<])')
def soude(b):
    """Titres : pas de coupure avant « : » ou « ? », ni au milieu de « 59 Cézanne » ou d'« Aix-en-Provence » (les espaces du texte ne changent pas)."""
    b = re.sub(r'(<[^>]*>)|([^<]+)', lambda m: m[1] or NS.sub(lambda x: f'<span class="mag-ns{" mag-ns-l" if "-" in x[0] and len(x[0].replace("&nbsp;", " ")) > 16 and not re.search("Aix|Victoire", x[0]) else ""}">{x[0]}</span>', m[2]), b)
    # « Aix-en-Provence » déjà protégé par la page : le deux-points qui suit reste avec lui
    return re.sub(r'(<span class="blog-nowrap">(?:<span class="mag-ns">[^<]*</span>|[^<]*)</span>(?:&nbsp;|\u00a0)[:;?!»])', r'<span class="mag-ns">\1</span>', b)
def intitules(b):
    """<li><strong>Intitulé</strong> : texte → l'intitulé et sa ponctuation forment un seul bloc, dont le deux-points ne part jamais seul à la ligne."""
    def f(m):
        t = re.sub(r'([^\s<>]+)(</strong>)?( [:;?!»])', lambda x: x[0] if x[2] else f'<span class="mag-ns">{x[1]}{x[3]}</span>', m[2])
        t = re.sub(r'(<[^>]*>)|(?<![^\s>])(?=[^\s<>]{4,16}(?:\s|<|$))([^\s<>-]+(?:-[^\s<>-]+)+)(?=\s|<|$)(?!(?:\s|&nbsp;)[:;?!»])', lambda x: x[1] or f'<span class="mag-ns">{x[2]}</span>', t)       # « est-il », « puis-je » d'un seul tenant
        return f'{m[1]}<span class="mag-intitule">{t}</span>'
    return re.sub(r'(<li>\s*)(<strong>(?:(?!</strong>).)*</strong>(?:(?:\s|&nbsp;)*[:;?!]|[,.](?=\s))?)', f, b, flags=re.S)

def tableau(b):
    """Tableau de 3 colonnes ou plus, sans colonne numérique : chaque cellule connaît son en-tête (présentation en fiches sur téléphone)."""
    tetes = [re.sub(r'<[^>]+>', ' ', x).strip() for x in re.findall(r'<th\b[^>]*scope="col"[^>]*>(.*?)</th>', b, re.S)]
    valeurs = [re.sub(r'<[^>]+>|&nbsp;', ' ', x).strip() for x in re.findall(r'<td\b[^>]*>(.*?)</td>', b, re.S)]
    if len(tetes) < 3 or (len(tetes) == 3 and max(map(len, valeurs)) <= 16): return plus(b, 'mag-t2')      # tient tel quel sur téléphone
    if max(map(len, valeurs)) <= 14: return plus(b, 'mag-t2' if len(tetes) == 4 else 'mag-tn')               # chiffres courts : un vrai tableau, pas des fiches
    longues = 'class="num"' in b and max(len(re.sub(r'<[^>]+>', '', x)) for x in re.findall(r'<th\b[^>]*scope="row"[^>]*>(.*?)</th>', b, re.S) or ['']) > 45       # intitulé de ligne = une phrase
    if 'class="num"' in b and not longues: return plus(b, 'mag-tn')
    def ligne(m):
        i = iter(tetes)
        return re.sub(r'<(th|td)\b([^>]*)>', lambda c: f'<{c[1]}{c[2]} data-mag-l="{next(i)}">', m[0])
    corps = re.search(r'<tbody.*?</tbody>', b, re.S)
    return plus(b.replace(corps[0], re.sub(r'<tr\b.*?</tr>', ligne, corps[0], flags=re.S)), 'mag-t3 mag-t3-l' if longues else 'mag-t3')

def convertit(slug, c):
    c = lit_compo(c)
    f = f'{R}/blog/{slug}.html'; s = avant = open(f, encoding='utf-8').read()
    s = nettoie(s)
    # ── corps
    a = s.index('<article class="post-body">') + len('<article class="post-body">'); z = s.index('</article>', a)
    bl = blocs(s[a:z])
    # sommaire : dans la grille ou déjà déplacé dans le corps
    toc = next((b for b in bl if 'post-toc' in classes(b)), None)
    if toc: bl.remove(toc)
    else:
        i = s.index('<aside class="post-toc"'); j = s.index('</aside>', i) + 8; toc = s[i:j]; s = s[:i].rstrip() + '\n\n    ' + s[j:].lstrip()
        a = s.index('<article class="post-body">') + len('<article class="post-body">'); z = s.index('</article>', a)
    # photos posées dans l'en-tête lors d'un passage précédent, puis photo(s) d'ouverture
    h0 = s.index('<header class="post-hero">'); h1 = s.index('</header>', h0)
    tete = s[h0:h1]; figs = re.findall(r'<figure\b.*?</figure>', tete, re.S); tete = re.sub(r'\s*<figure\b.*?</figure>', '', tete, flags=re.S).rstrip()
    ouv = c['ouverture'] if isinstance(c['ouverture'], list) else [c['ouverture']]
    heros = []
    for k, frag in enumerate(ouv):
        g = next((x for x in figs if frag in x), None)
        if not g:
            n = next(n for n, b in enumerate(bl) if frag in b and '<figure' in b)
            if nom(bl[n]) == 'figure': g = bl.pop(n)
            else: g = re.search(r'<figure\b.*?</figure>', bl[n], re.S)[0]; bl[n] = bl[n].replace(g, '')
        g = re.sub(r' (?:loading|decoding|fetchpriority|sizes|style)="[^"]*"', '', g)
        g = g.replace('<img ', f'<img sizes="{c["sizes"]}" ' + ('fetchpriority="high" ' if k == 0 else ''), 1)
        g = re.sub(r'\s*/?>(\s*</figure>)', rf' style="object-position:{c.get("cadrage", "50% 50%")}" />\1', g)
        heros.append(plus(g, 'mag-ouv' + (f' mag-ouv-{k + 1}' if len(ouv) > 1 else '')))
    tete = re.sub(r'<h1\b.*?</h1>', lambda m: soude(m[0]), tete, flags=re.S)
    tete += '\n    ' + '\n    '.join(heros) + '\n  '
    # ── chapitres
    intro, chaps, fin, prog = [], [], [], []
    cible = intro
    for b in bl:
        k = classes(b)
        if 'post-callout--programme' in k and not fin: prog.append(b); continue
        if 'post-faq' in k: cible = fin
        if nom(b) == 'h2' and cible is not fin: chaps.append((ident(b), [b])); cible = chaps[-1][1]; continue
        cible.append(b)
    par_id = dict(chaps)
    for i, frag in c.get('ouvre', {}).items():
        src = next(l for _, l in chaps if any(frag in b and nom(b) == 'figure' for b in l)); b = next(b for b in src if frag in b and nom(b) == 'figure')
        src.remove(b); par_id[i].insert(0, b)
    for i, rang, g in c.get('ajouts', []): par_id[i].insert(rang, g)
    if c.get('lettrine'):
        i, n = c['lettrine']; l = par_id[i]; ps = [k for k, b in enumerate(l) if nom(b) == 'p']; l[ps[n]] = plus(l[ps[n]], 'mag-lettrine')
    for i, t in c.get('grands', []):
        l = par_id[i]; n = next(n for n, b in enumerate(l) if t in b); l[n] = l[n].replace(t, f'<span class="mag-grand">{t}</span>', 1)
    def habille(b):
        if 'post-table-wrap' in classes(b) and 'doc-wrap' not in classes(b): b = tableau(b)
        if nom(b) in ('h2', 'h3') or 'post-lead' in classes(b): b = soude(b)
        if nom(b) in ('ul', 'ol') or 'post-essentiel' in classes(b): b = intitules(b)
        b = re.sub(r'<p class="post-callout-title">.*?</p>', lambda m: soude(m[0]), b, flags=re.S)
        if '<figure' in b:
            for frag, cl in c.get('figures', {}).items():
                if frag in b: b = plus(b, cl)
        return b
    corps = [f'<div class="mag-w mag-tete">\n      ' + '\n      '.join([habille(b) for b in intro if 'post-lead' in classes(b)] + ([toc] if c.get('sommaire') != 'colonne' else [])
             + [habille(b) for b in intro if 'post-lead' not in classes(b)]) + '\n      </div>']
    for n, (i, l) in enumerate(chaps):
        # des paragraphes « Intitulé. Texte » qui se suivent : chacun son petit titre, au lieu d'une attaque pour le premier seulement
        court = lambda b: nom(b) == 'p' and re.match(r'<p>\s*<strong>[^<]{1,60}\.</strong>', b)
        l = [plus(b, 'mag-cle') if court(b) and any(court(x) for x in l[max(k - 1, 0):k] + l[k + 1:k + 2]) else b for k, b in enumerate(l)]
        l = [plus(b, 'mag-attaque') if k and nom(b) == 'p' and re.match(r'<p>\s*<strong>', b) and nom(l[k - 1]) == 'h2' else b for k, b in enumerate(l)]
        l = [plus(b, 'mag-seule') if 'mag-attaque' in classes(b) and re.search(r'</strong>\s*</p>$', b) and b.count('<strong') == 1 else b for b in l]
        l = [re.sub(r'<strong>.*?</strong>', lambda m: soude(m[0]), b, count=1, flags=re.S) if 'mag-attaque' in classes(b) else b for b in l]
        l = [habille(b) for b in l]
        for _, d, f_, cl in sorted((g for g in c.get('groupes', []) if g[0] == i), key=lambda g: -g[1]):
            l[d:f_ + 1] = [f'<div class="mag-w mag-groupe {cl}">\n      ' + '\n      '.join(l[d:f_ + 1]) + '\n      </div>']
        if i in c.get('paires', []):
            k = next(k for k, b in enumerate(l) if nom(b) == 'h3'); g = []
            for b in l[k:]:
                if nom(b) == 'h3': g.append([])
                g[-1].append(b)
            reste = []
            while len(g[-1]) > 2 and i in c.get('sortie', []): reste.insert(0, g[-1].pop())
            l = l[:k] + [f'<div class="mag-w mag-paires{" mag-entrees" if "mag-repertoire" in c.get("variante", "") else ""}">\n      ' + '\n      '.join('<div class="mag-w mag-colonne">\n      ' + '\n      '.join(x) + '\n      </div>' for x in g) + '\n      </div>'] + reste
        rep = c.get('reperes', {}).get(i); cl = c.get('chapitres', {}).get(i, '')
        if prog and n == len(chaps) - 1 and i == 'programme' and all(nom(b) in ('h2', 'p', 'figure') for b in l): cl = (cl + ' mag-ch-programme').strip()
        corps.append(f'<section class="mag-w mag-ch mag-ch-{n + 1} {cl}"'.replace(' "', '"') + (f' data-mag-repere="{rep}"' if rep else '') + '>\n      ' + '\n      '.join(l) + '\n      </section>')
    corps += [habille(b) for b in prog]
    if c.get('credits'):
        n = next(n for n, b in enumerate(fin) if 'post-sources' in classes(b)); fin[n] = fin[n].replace('</ul>', '</ul>\n        ' + c['credits'], 1) if '</ul>' in fin[n] else fin[n]
    corps.append('<div class="mag-w mag-fin">\n      ' + '\n      '.join(fin) + '\n      </div>')
    s = s[:a] + '\n\n      ' + '\n\n      '.join(corps) + '\n\n    ' + s[z:]
    if c.get('sommaire') == 'colonne': s = s.replace('<article class="post-body">', toc + '\n\n    <article class="post-body">', 1)
    s = s.replace(s[h0:h1], tete, 1) if s[h0:h1] else s
    s = re.sub(r'(<span class="post-card-title">)(.*?)(</span>\s*</a>)', lambda m: m[1] + soude(m[2]) + m[3], s, flags=re.S)
    s = re.sub(r'<h2 id="cta-titre">.*?</h2>', lambda m: soude(m[0]), s, flags=re.S)
    # ── page : feuille de style et classe du format
    s = re.sub(r'/(?:blog|articles)\.css\?v=', '/articles.css?v=', s, count=1)
    cl = f'mag mag-{c["format"]}' + (' ' + c['variante'] if c.get('variante') else '')
    if c.get('ouv'):
        n = len(re.sub(r'<[^>]+>', '', re.search(r'<h1\b.*?</h1>', s, re.S)[0]).replace('&nbsp;', ' ').strip())
        cl += ' mag-tres-long' if n > 88 else ' mag-long' if n > 60 else ''
    s = re.sub(r'<body class="([^"]*)"', rf'<body class="\1 {cl}"', s, count=1)
    if s != avant: open(f, 'w', encoding='utf-8').write(s)
    print(('mis à jour  ' if s != avant else 'inchangé    ') + slug, f'({c["format"]}, {len(chaps)} chapitres)')

if __name__ == '__main__':
    for slug in sys.argv[1:] or ARTICLES: convertit(slug, ARTICLES[slug])
