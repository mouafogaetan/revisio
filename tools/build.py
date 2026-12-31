#!/usr/bin/env python3
"""Génère le site statique Révisio (GitHub Pages).
Usage :  python tools/build.py            (lit site.config.json et ./contenu)
Sortie : dossier ./docs  (à publier)  — voir LISEZMOI.md
"""
import json, glob, os, re, shutil, html, datetime, sys, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, 'site.config.json'), encoding='utf-8'))
BASE = CFG['base_url'].rstrip('/') + '/'
OUT = os.path.join(ROOT, 'docs')
APK = CFG['apk_url']; WA = CFG.get('whatsapp', '').strip()
TODAY = datetime.date.today().isoformat()
esc = lambda s: html.escape(str(s), quote=True)

def slug(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

# ---------- données ----------
CLASSES = {  # id -> (label, slug, niveau, ordre)
 '6e': ('Sixième (6e)', '6eme', 'Collège', 1),
 '5e': ('Cinquième (5e)', '5eme', 'Collège', 2),
 '4e': ('Quatrième (4e)', '4eme', 'Collège', 3),
 '3eme': ('Troisième (3e)', '3eme', 'Collège', 4),
 '2nd-a': ('Seconde A', 'seconde-a', 'Lycée', 5),
 '2nd-c': ('Seconde C', 'seconde-c', 'Lycée', 6),
 '1re-a': ('Première A', 'premiere-a', 'Lycée', 7),
 '1re-c': ('Première C', 'premiere-c', 'Lycée', 8),
 '1re-d': ('Première D', 'premiere-d', 'Lycée', 9),
 'tle-a': ('Terminale A', 'terminale-a', 'Lycée', 10),
 'tle-c': ('Terminale C', 'terminale-c', 'Lycée', 11),
 'tle-d': ('Terminale D', 'terminale-d', 'Lycée', 12),
}
MAT = {  # id -> (nom affiché, mots-clés, emoji)
 'maths': ('Mathématiques', 'maths, mathématiques', '📐'), 'physique': ('Physique', 'physique', '⚛️'),
 'chimie': ('Chimie', 'chimie', '🧪'), 'svt': ('SVT', 'SVT, sciences de la vie et de la Terre, SVTEEHB', '🧬'),
 'pct': ('PCT', 'PCT, physique chimie technologie', '🔬'), 'info': ('Informatique', 'informatique, info', '💻'),
 'histoire': ('Histoire', 'histoire', '🏛️'), 'geo': ('Géographie', 'géographie, géo', '🌍'),
 'ecm': ('Éducation Civique et Morale (ECM)', 'ECM, éducation civique et morale, éducation à la citoyenneté', '⚖️'),
 'francais': ('Français', 'français, littérature, dissertation, commentaire', '📚'), 'philo': ('Philosophie', 'philosophie, philo', '🤔'),
 'anglais': ('Anglais', 'anglais, English', '🇬🇧'), 'espagnol': ('Espagnol', 'espagnol', '🇪🇸'), 'allemand': ('Allemand', 'allemand', '🇩🇪'),
}
data = []  # (classe_id, mat_id, chapitres)
for f in sorted(glob.glob(os.path.join(ROOT, 'contenu', '**', '*.json'), recursive=True)):
    d = json.load(open(f, encoding='utf-8'))
    if d['idClasse'] not in CLASSES: print('ignoré (classe non gérée par le site):', f); continue
    data.append((d['idClasse'], d['idMatiere'], d['chapitres']))
by_class = {}; by_mat = {}; pair = {}
for c, m, ch in data:
    by_class.setdefault(c, []).append(m); by_mat.setdefault(m, []).append(c); pair[(c, m)] = ch
nb_lessons = lambda ch: sum(len(x['lessons']) for x in ch)
TOT_L = sum(nb_lessons(ch) for ch in pair.values()); TOT_C = sum(len(ch) for ch in pair.values())

# ---------- gabarit ----------
pages = []  # (url relatif, priorité)
def rel(depth): return '../' * depth
def write(path, content, prio='0.6', index=True):
    full = os.path.join(OUT, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(content)
    if index and path.endswith('index.html'):
        pages.append((path[:-10], prio))

def jsonld(*objs): return '<script type="application/ld+json">' + json.dumps(list(objs) if len(objs) > 1 else objs[0], ensure_ascii=False, separators=(',', ':')) + '</script>'
ORG = {"@type": "Organization", "@id": BASE + "#org", "name": "Révisio", "url": BASE, "logo": BASE + "assets/icon-512.png"}
def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement":
        [{"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(items)]}

def layout(path, title, desc, body, depth, ld='', keywords='', og_type='website', bc=None):
    r = rel(depth); url = BASE + path
    bch = ''
    if bc:
        bch = '<nav class="bc" aria-label="Fil d’Ariane">' + ' › '.join(
            f'<a href="{r}{u}">{esc(n)}</a>' if u is not None else f'<span>{esc(n)}</span>' for n, u in bc) + '</nav>'
    ver = CFG.get('google_verification', '').strip()
    gv = f'<meta name="google-site-verification" content="{esc(ver)}">' if ver else ''
    wa = f'<a class="btn ghost" href="{esc(WA)}" rel="noopener">Contacter le support</a>' if WA else ''
    return f'''<!doctype html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{f'<meta name="keywords" content="{esc(keywords)}">' if keywords else ''}
<link rel="canonical" href="{esc(url)}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<meta name="theme-color" content="#4f46e5">
{gv}
<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="Révisio"><meta property="og:locale" content="fr_FR">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(url)}"><meta property="og:image" content="{BASE}assets/og-image.png">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{BASE}assets/og-image.png">
<link rel="icon" href="{r}assets/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{r}assets/icon-512.png">
<link rel="stylesheet" href="{r}assets/style.css">
{ld}
</head><body>
<header class="top"><div class="wrap bar">
<a class="brand" href="{r}"><img src="{r}assets/favicon.svg" alt="" width="30" height="30"><span>Révisio</span></a>
<nav class="menu" aria-label="Navigation principale">
<a href="{r}classes/">Classes</a><a href="{r}matieres/">Matières</a><a href="{r}epreuves-et-concours/">Épreuves &amp; concours</a><a href="{r}application-de-revision/">L’application</a><a href="{r}gagner-de-l-argent/">Parrainage</a>
<a class="btn small" href="{esc(APK)}">Télécharger</a></nav></div></header>
<main class="wrap">{bch}{body}</main>
<footer><div class="wrap">
<div class="fcols"><div><strong>Révisio</strong><p>Cours, exercices, QCM et épreuves corrigées de la 6e à la Terminale. Application Android de révision pour le programme camerounais.</p></div>
<div><strong>Classes</strong>{''.join(f'<a href="{r}cours/{CLASSES[c][1]}/">{esc(CLASSES[c][0])}</a>' for c in sorted(by_class, key=lambda c: CLASSES[c][3]))}</div>
<div><strong>Matières</strong>{''.join(f'<a href="{r}matieres/{m}/">{esc(MAT[m][0].split(" (")[0])}</a>' for m in MAT if m in by_mat)}</div>
<div><strong>Liens</strong><a href="{r}application-de-revision/">Application de révision</a><a href="{r}epreuves-et-concours/">Épreuves et concours</a><a href="{r}gagner-de-l-argent/">Programme de parrainage</a><a href="{esc(APK)}">Télécharger l’APK</a>{wa}</div></div>
<p class="copy">© {datetime.date.today().year} Révisio. Les noms de matières et de classes suivent les programmes officiels en vigueur au Cameroun (sous-système francophone).</p>
</div></footer></body></html>'''

def cta(r, titre='Révise avec Révisio sur ton téléphone'):
    return f'''<section class="cta"><h2>{esc(titre)}</h2><p>Cours, exercices, QCM, épreuves et correction par IA. Télécharge l’application Android et commence ta séance du jour.</p>
<a class="btn" href="{esc(APK)}">Télécharger l’application (APK)</a> <a class="btn ghost" href="{r}application-de-revision/">Voir les fonctionnalités</a></section>'''

def mname(m): return MAT[m][0]
def short(m): return MAT[m][0].replace(' (ECM)', '').replace('Éducation Civique et Morale', 'ECM')

# ---------- assets ----------
os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
for f in os.listdir(os.path.join(ROOT, 'assets')): shutil.copy(os.path.join(ROOT, 'assets', f), os.path.join(OUT, 'assets', f))
open(os.path.join(OUT, '.nojekyll'), 'w').write('')

# ---------- accueil ----------
FAQ = [
 ("Qu’est-ce que Révisio ?", "Révisio est une application Android de révision pour les élèves du Cameroun. Elle regroupe des leçons, des exercices corrigés, des QCM et des épreuves, organisés selon les programmes officiels, avec une séance de révision quotidienne adaptée à ton temps disponible."),
 ("Quelles classes et quelles matières sont disponibles ?", f"Le contenu couvre actuellement de la 6e à la Terminale (séries A, C et D), soit {TOT_C} chapitres et {TOT_L} leçons : mathématiques, physique, chimie, SVT, PCT, informatique, histoire, géographie, ECM, français, philosophie, anglais, espagnol et allemand selon la classe."),
 ("Les cours et exercices suivent-ils le programme officiel ?", "Oui. Chaque matière est découpée en chapitres et en leçons qui reprennent les compétences et les objectifs du programme camerounais de la classe concernée."),
 ("Puis-je préparer le BEPC, le Probatoire, le Baccalauréat ou un concours ?", "Révisio te propose des épreuves à composer, notées et corrigées, ainsi que des exercices par chapitre. Ils servent à te préparer aux examens de 3e, de Première et de Terminale et aux épreuves de concours d’entrée qui s’appuient sur ces programmes."),
 ("Comment fonctionne la correction par intelligence artificielle ?", "Tu prends en photo ta copie ou ton exercice, l’application l’envoie à un modèle d’IA qui renvoie une note détaillée et des conseils. Le nombre de corrections par jour dépend de ton abonnement."),
 ("Faut-il une connexion Internet ?", "Une fois les packs de cours téléchargés sur ton téléphone, tu peux réviser sans connexion. Internet sert à télécharger les packs, à t’abonner et à utiliser la correction par IA."),
 ("Comment installer l’application ?", "Télécharge le fichier APK depuis le bouton « Télécharger », ouvre-le sur ton téléphone Android et autorise l’installation depuis cette source si Android te le demande."),
 ("Comment payer l’abonnement ?", "Le paiement se fait par Mobile Money depuis l’application : tu suis les instructions affichées, puis ton paiement est validé."),
]
hero = f'''
<section class="hero"><div>
<p class="kicker">Application de révision · Cameroun · 6e à Terminale</p>
<h1>Révise tes cours, exercices et épreuves, chaque jour, sur ton téléphone</h1>
<p class="lead">Révisio organise ta révision selon le programme officiel : leçons, exercices corrigés, QCM et épreuves de la 6e à la Terminale. Une séance du jour adaptée à ton temps, des rappels, et une correction par IA de tes copies.</p>
<p><a class="btn" href="{esc(APK)}">Télécharger l’application Android</a> <a class="btn ghost" href="classes/">Parcourir les programmes</a></p>
<ul class="stats"><li><b>{TOT_L}</b> leçons</li><li><b>{TOT_C}</b> chapitres</li><li><b>{len(by_mat)}</b> matières</li><li><b>{len(by_class)}</b> classes</li></ul>
</div>
<div class="phone" aria-hidden="true"><div class="screen"><b>Aujourd’hui</b><span class="chip">Séance de 60 min</span>
<div class="task">📖 Leçon · Dérivation</div><div class="task">✍️ Exercice · Limites</div><div class="task">✅ QCM · Suites numériques</div><div class="task done">🎯 Épreuve · 20 pts</div></div></div>
</section>
<section><h2>Tout pour réviser en un seul endroit</h2><div class="grid3">
<article class="card"><h3>📖 Cours et leçons</h3><p>Des leçons structurées par chapitre, avec objectifs, formules rendues proprement et lecture à voix haute.</p></article>
<article class="card"><h3>✍️ Exercices corrigés</h3><p>Des exercices pour chaque chapitre, avec corrigés détaillés pour comprendre la méthode, pas seulement le résultat.</p></article>
<article class="card"><h3>✅ QCM</h3><p>Des quiz rapides pour vérifier ce que tu as retenu avant le devoir ou l’examen.</p></article>
<article class="card"><h3>🎯 Épreuves</h3><p>Compose des épreuves de 20 ou 40 points à partir des chapitres de ton choix, puis fais-les corriger.</p></article>
<article class="card"><h3>🤖 Correction par IA</h3><p>Photographie ta copie : note détaillée, points forts, erreurs et conseils pour progresser.</p></article>
<article class="card"><h3>⏰ Séance du jour et rappels</h3><p>Dis combien de temps tu as : Révisio compose la séance et te rappelle de réviser chaque jour.</p></article></div></section>
<section><h2>Programmes disponibles par classe</h2><div class="grid3">'''
for c in sorted(by_class, key=lambda c: CLASSES[c][3]):
    n = sum(nb_lessons(pair[(c, m)]) for m in by_class[c])
    hero += f'<a class="card link" href="cours/{CLASSES[c][1]}/"><h3>{esc(CLASSES[c][0])}</h3><p>{len(by_class[c])} matières · {n} leçons</p><span>Voir le programme →</span></a>'
hero += '</div></section><section><h2>Les matières couvertes</h2><p class="chips">'
for m in MAT:
    if m in by_mat: hero += f'<a class="chip big" href="matieres/{m}/">{MAT[m][2]} {esc(short(m))}</a>'
hero += f'''</p></section>
<section class="two"><div><h2>Prépare le BEPC, le Probatoire, le Bac et les concours</h2>
<p>Les épreuves de Révisio suivent les chapitres du programme : tu t’entraînes dans les conditions de l’examen, puis tu corriges. C’est aussi un bon support pour préparer les concours d’entrée, qui reprennent les programmes de 3e, de Première et de Terminale.</p>
<p><a class="btn ghost" href="epreuves-et-concours/">Épreuves et préparation aux concours</a></p></div>
<div><h2>Recommande Révisio et gagne</h2><p>Partage ton code promo : tes camarades profitent d’une réduction sur leur premier abonnement. Un moyen simple de rendre service et de gagner un complément sans quitter ton téléphone.</p>
<p><a class="btn ghost" href="gagner-de-l-argent/">Le programme de parrainage</a></p></div></section>
<section><h2>Questions fréquentes</h2>{''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in FAQ)}</section>
{cta('')}'''
ld = jsonld(
  {"@context": "https://schema.org", "@graph": [ORG,
   {"@type": "WebSite", "@id": BASE + "#site", "url": BASE, "name": "Révisio", "inLanguage": "fr", "publisher": {"@id": BASE + "#org"}},
   {"@type": "MobileApplication", "name": "Révisio", "operatingSystem": "ANDROID", "applicationCategory": "EducationalApplication",
    "inLanguage": "fr", "downloadUrl": APK, "url": BASE,
    "description": "Application de révision : cours, exercices corrigés, QCM et épreuves de la 6e à la Terminale (programme camerounais), avec correction par IA.",
    "publisher": {"@id": BASE + "#org"}},
   {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]})
write('index.html', layout('', 'Révisio – Application de révision : cours, exercices et épreuves de la 6e à la Terminale',
  f'Révise tes cours, exercices, QCM et épreuves de la 6e à la Terminale (maths, physique, chimie, SVT, histoire, ECM, anglais, français…). Application Android avec correction par IA.',
  hero, 0, ld, 'application de révision, cours, exercices, épreuves, programme Cameroun, BEPC, probatoire, baccalauréat, concours', bc=None), '1.0')

# ---------- liste des classes ----------
def class_card(c, r):
    n = sum(nb_lessons(pair[(c, m)]) for m in by_class[c])
    return f'<a class="card link" href="{r}cours/{CLASSES[c][1]}/"><h3>{esc(CLASSES[c][0])}</h3><p>{esc(CLASSES[c][2])} · {len(by_class[c])} matières · {n} leçons</p><span>Voir le programme →</span></a>'
ordered = sorted(by_class, key=lambda c: CLASSES[c][3])
body = '<h1>Cours et programmes par classe</h1><p class="lead">Choisis ta classe pour voir les matières, les chapitres et les leçons au programme.</p><div class="grid3">' + ''.join(class_card(c, '../') for c in ordered) + '</div>' + cta('../')
write('classes/index.html', layout('classes/', 'Programmes par classe : 6e à Terminale | Révisio', 'Programmes, cours et exercices de la 6e à la Terminale (séries A, C et D) : toutes les matières et tous les chapitres.', body, 1, bc=[('Accueil', ''), ('Classes', None)]), '0.8')

# ---------- liste des matières ----------
body = '<h1>Cours et exercices par matière</h1><p class="lead">Retrouve une matière dans toutes les classes où elle est enseignée.</p><div class="grid3">'
for m in MAT:
    if m in by_mat:
        body += f'<a class="card link" href="../matieres/{m}/"><h3>{MAT[m][2]} {esc(mname(m))}</h3><p>{", ".join(esc(CLASSES[c][0]) for c in sorted(by_mat[m], key=lambda c: CLASSES[c][3]))}</p><span>Voir les cours →</span></a>'
body += '</div>' + cta('../')
write('matieres/index.html', layout('matieres/', 'Cours et exercices par matière : maths, physique, chimie, SVT, histoire, anglais… | Révisio', 'Maths, physique, chimie, SVT, informatique, histoire, géographie, ECM, français, philosophie, anglais, espagnol, allemand : cours et exercices par matière.', body, 1, bc=[('Accueil', ''), ('Matières', None)]), '0.8')

# ---------- page classe ----------
for c in ordered:
    lab, cs = CLASSES[c][0], CLASSES[c][1]
    n = sum(nb_lessons(pair[(c, m)]) for m in by_class[c])
    body = f'<h1>Programme de {esc(lab)} : cours, exercices et épreuves</h1><p class="lead">Révisio couvre {len(by_class[c])} matières en {esc(lab)} : {n} leçons organisées en chapitres selon le programme officiel.</p><div class="grid3">'
    for m in by_class[c]:
        ch = pair[(c, m)]
        body += f'<a class="card link" href="../{cs}-{m}/"><h3>{MAT[m][2]} {esc(short(m))}</h3><p>{len(ch)} chapitres · {nb_lessons(ch)} leçons</p><span>Voir le programme →</span></a>'
    body += '</div>' + cta('../../')
    write(f'cours/{cs}/index.html', layout(f'cours/{cs}/', f'Programme {lab} : cours, exercices et épreuves de toutes les matières | Révisio',
      f'Programme complet de {lab} : ' + ', '.join(short(m) for m in by_class[c]) + '. Cours, exercices corrigés, QCM et épreuves.', body, 2,
      jsonld(crumbs([('Accueil', ''), ('Classes', 'classes/'), (lab, f'cours/{cs}/')])), f'programme {lab}, cours {lab}, exercices {lab}, épreuves {lab}',
      bc=[('Accueil', ''), ('Classes', 'classes/'), (lab, None)]), '0.8')

# ---------- page classe × matière ----------
for (c, m), ch in pair.items():
    lab, cs = CLASSES[c][0], CLASSES[c][1]; nm = short(m)
    title = f'{nm} {lab} : cours, leçons, exercices et épreuves | Révisio'
    first = ch[0]['competenceChapitre']
    desc = f'Programme de {nm} en {lab} : {len(ch)} chapitres et {nb_lessons(ch)} leçons ({", ".join(x["titreChapitre"] for x in ch[:3])}…). Cours, exercices corrigés, QCM et épreuves.'
    body = f'<h1>{esc(nm)} en {esc(lab)} : programme, cours et exercices</h1>'
    body += f'<p class="lead">Retrouve le programme de {esc(nm.lower() if m!="ecm" else nm)} de {esc(lab)} en {len(ch)} chapitres et {nb_lessons(ch)} leçons. Chaque chapitre indique la compétence visée, les leçons et les types d’exercices travaillés dans Révisio.</p>'
    body += '<nav class="toc" aria-label="Sommaire"><b>Sommaire</b><ol>' + ''.join(f'<li><a href="#{slug(x["idChapitre"])}">{esc(x["titreChapitre"])}</a></li>' for x in ch) + '</ol></nav>'
    for x in sorted(ch, key=lambda x: x['ordreChapitre']):
        body += f'<section class="chap" id="{slug(x["idChapitre"])}"><h2>Chapitre {x["ordreChapitre"]} : {esc(x["titreChapitre"])}</h2>'
        body += f'<p class="meta">Trimestre {x["trimestreChapitre"]}</p>' if x.get('trimestreChapitre') else ''
        body += f'<p><b>Compétence visée.</b> {esc(x["competenceChapitre"])}</p><h3>Leçons</h3><ol class="lessons">'
        for l in sorted(x['lessons'], key=lambda l: l['ordreLesson']):
            obj = l.get('objectifsLesson') or []
            body += f'<li><b>{esc(l["titreLesson"])}</b>' + (('<ul>' + ''.join(f'<li>{esc(o)}</li>' for o in obj) + '</ul>') if obj else '') + '</li>'
        body += f'</ol><p><b>Exercices types.</b> {esc(x["exercicesChapitre"])}</p></section>'
    others = [mm for mm in by_class[c] if mm != m]
    body += '<h2>Autres matières en ' + esc(lab) + '</h2><p class="chips">' + ''.join(f'<a class="chip" href="../{cs}-{mm}/">{esc(short(mm))}</a>' for mm in others) + '</p>'
    sm = [cc for cc in by_mat[m] if cc != c]
    if sm: body += f'<h2>{esc(nm)} dans les autres classes</h2><p class="chips">' + ''.join(f'<a class="chip" href="../{CLASSES[cc][1]}-{m}/">{esc(CLASSES[cc][0])}</a>' for cc in sorted(sm, key=lambda k: CLASSES[k][3])) + '</p>'
    body += cta('../../')
    course = {"@context": "https://schema.org", "@type": "Course", "name": f'{nm} – {lab}', "description": desc, "inLanguage": "fr",
              "provider": {"@type": "Organization", "name": "Révisio", "sameAs": BASE}, "educationalLevel": lab,
              "hasPart": [{"@type": "Course", "name": x['titreChapitre'], "description": x['competenceChapitre']} for x in ch]}
    write(f'cours/{cs}-{m}/index.html', layout(f'cours/{cs}-{m}/', title, desc, body, 2,
      jsonld(course, crumbs([('Accueil', ''), ('Classes', 'classes/'), (lab, f'cours/{cs}/'), (nm, f'cours/{cs}-{m}/')])),
      f'{nm} {lab}, cours {nm} {lab}, exercices {nm} {lab}, programme {nm} {lab}, épreuves {nm} {lab}, ' + MAT[m][1],
      bc=[('Accueil', ''), ('Classes', 'classes/'), (lab, 'cours/' + cs + '/'), (nm, None)], og_type='article'), '0.9')

# ---------- page matière ----------
for m in by_mat:
    nm = short(m)
    cls = sorted(by_mat[m], key=lambda k: CLASSES[k][3])
    body = f'<h1>Cours et exercices de {esc(nm)} de la 6e à la Terminale</h1><p class="lead">{esc(nm)} est disponible dans Révisio pour {len(cls)} classe(s) : cours par chapitre, exercices corrigés, QCM et épreuves.</p>'
    for c in cls:
        ch = pair[(c, m)]
        body += f'<section class="chap"><h2><a href="../../cours/{CLASSES[c][1]}-{m}/">{esc(nm)} en {esc(CLASSES[c][0])}</a></h2><p>{len(ch)} chapitres · {nb_lessons(ch)} leçons</p><ul class="cols">' + ''.join(f'<li>{esc(x["titreChapitre"])}</li>' for x in ch) + '</ul></section>'
    body += cta('../../')
    write(f'matieres/{m}/index.html', layout(f'matieres/{m}/', f'Cours et exercices de {nm} (6e à Terminale) | Révisio',
      f'{nm} : programme, cours, exercices corrigés et épreuves en ' + ', '.join(CLASSES[c][0] for c in cls) + '.', body, 2,
      jsonld(crumbs([('Accueil', ''), ('Matières', 'matieres/'), (nm, f'matieres/{m}/')])), f'cours {nm}, exercices {nm}, épreuves {nm}, programme {nm}, ' + MAT[m][1],
      bc=[('Accueil', ''), ('Matières', 'matieres/'), (nm, None)]), '0.8')

# ---------- épreuves & concours ----------
body = f'''<h1>Épreuves, sujets et préparation aux concours</h1>
<p class="lead">Entraîne-toi avec des épreuves construites à partir des chapitres du programme, puis fais-les corriger. Une préparation utile pour le BEPC, le Probatoire, le Baccalauréat et les concours d’entrée qui reprennent ces programmes.</p>
<h2>Comment ça marche</h2><ol class="steps"><li><b>Choisis ta classe et ta matière.</b> Révisio connaît les chapitres du programme.</li><li><b>Génère une épreuve</b> de 20 ou 40 points à partir des chapitres que tu veux travailler.</li><li><b>Compose-la</b> dans les conditions de l’examen.</li><li><b>Fais-la corriger</b> : prends ta copie en photo et reçois une note détaillée et des conseils.</li></ol>
<h2>Pour quels examens et concours ?</h2><ul><li>BEPC (classe de 3e)</li><li>Probatoire (classes de Première)</li><li>Baccalauréat (classes de Terminale A, C et D)</li><li>Concours d’entrée dans les écoles et grandes écoles, dont les épreuves de culture générale et de sciences s’appuient sur les programmes de lycée</li></ul>
<h2>Matières pour lesquelles tu peux t’entraîner</h2><p class="chips">{''.join(f'<a class="chip big" href="../matieres/{m}/">{MAT[m][2]} {esc(short(m))}</a>' for m in MAT if m in by_mat)}</p>
<p class="note">Révisio génère des épreuves d’entraînement à partir du programme : il ne s’agit pas des sujets officiels des examens.</p>{cta('../')}'''
write('epreuves-et-concours/index.html', layout('epreuves-et-concours/', 'Épreuves corrigées et préparation aux concours, BEPC, Probatoire, Bac | Révisio',
  'Entraîne-toi avec des épreuves de 20 ou 40 points par matière, corrigées par IA : préparation au BEPC, au Probatoire, au Baccalauréat et aux concours.', body, 1,
  jsonld(crumbs([('Accueil', ''), ('Épreuves et concours', 'epreuves-et-concours/')])), 'épreuves, sujets, concours, BEPC, probatoire, baccalauréat, correction, préparation',
  bc=[('Accueil', ''), ('Épreuves et concours', None)]), '0.8')

# ---------- application ----------
body = f'''<h1>Révisio, l’application de révision pour les élèves de la 6e à la Terminale</h1>
<p class="lead">Une séance de révision par jour, adaptée à ton temps, avec le programme officiel dans la poche.</p>
<div class="grid3"><article class="card"><h3>Séance du jour</h3><p>Tu indiques ta durée de révision (30, 60 min…), Révisio choisit les leçons, exercices et QCM dans l’ordre du programme.</p></article>
<article class="card"><h3>Rappels</h3><p>Des notifications pour ne pas sauter ta séance.</p></article>
<article class="card"><h3>Packs hors connexion</h3><p>Télécharge les packs de cours de tes matières puis révise sans Internet.</p></article>
<article class="card"><h3>Formules lisibles</h3><p>Les formules de maths et de physique s’affichent proprement, y compris dans la correction par IA.</p></article>
<article class="card"><h3>Épreuves de 20 ou 40 points</h3><p>Compose, chronomètre, corrige.</p></article>
<article class="card"><h3>Correction par IA</h3><p>Une note détaillée sur ta copie, avec des conseils.</p></article></div>
<h2>Installer Révisio sur Android</h2><ol class="steps"><li>Appuie sur « Télécharger l’application ».</li><li>Ouvre le fichier <code>revisio.apk</code> téléchargé.</li><li>Autorise l’installation depuis cette source si Android te le demande.</li><li>Crée ton profil : classe, matières, durée de révision.</li></ol>
<p><a class="btn" href="{esc(APK)}">Télécharger l’application (APK)</a></p><h2>Questions fréquentes</h2>{''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in FAQ)}'''
write('application-de-revision/index.html', layout('application-de-revision/', 'Application de révision pour élèves : séance du jour, QCM, épreuves, correction IA | Révisio',
  'Révisio est une application Android de révision : séance quotidienne, leçons, exercices corrigés, QCM, épreuves de 20 ou 40 points et correction par IA.', body, 1,
  jsonld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}, crumbs([('Accueil', ''), ('L’application', 'application-de-revision/')])),
  'application de révision, application révision élève, répétition, révision quotidienne, QCM, Android', bc=[('Accueil', ''), ('L’application', None)]), '0.9')

# ---------- parrainage ----------
body = f'''<h1>Programme de parrainage : recommande Révisio et gagne un complément en ligne</h1>
<p class="lead">Tu es étudiant, répétiteur ou simplement bien connecté ? Fais découvrir Révisio autour de toi avec ton code promo, depuis ton téléphone.</p>
<ol class="steps"><li><b>Installe Révisio</b> et crée ton compte.</li><li><b>Récupère ton code promo</b> personnel dans l’application.</li><li><b>Partage-le</b> avec tes camarades, tes élèves ou ton groupe WhatsApp.</li><li><b>Ils profitent d’une réduction</b> sur leur premier abonnement, et tu es récompensé selon les conditions du programme.</li></ol>
<p class="note">Les montants, les conditions et les modalités de retrait sont affichés dans l’application. Les gains dépendent du nombre de personnes qui s’abonnent avec ton code et ne sont pas garantis.</p>
<p><a class="btn" href="{esc(APK)}">Télécharger l’application</a></p>'''
write('gagner-de-l-argent/index.html', layout('gagner-de-l-argent/', 'Gagner de l’argent en ligne avec Révisio : programme de parrainage pour étudiants', 'Partage ton code promo Révisio : tes camarades profitent d’une réduction et tu gagnes un complément depuis ton téléphone. Job en ligne pour étudiants au Cameroun.', body, 1,
  jsonld(crumbs([('Accueil', ''), ('Parrainage', 'gagner-de-l-argent/')])), 'job en ligne, gagner de l’argent, parrainage, code promo, étudiant, Cameroun', bc=[('Accueil', ''), ('Parrainage', None)]), '0.6')

# ---------- 404, robots, sitemap ----------
write('404.html', layout('404.html', 'Page introuvable | Révisio', 'Page introuvable.', f'<h1>Page introuvable</h1><p><a class="btn" href="{BASE}">Retour à l’accueil</a></p>', 0).replace('index,follow', 'noindex'), index=False)
open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n')
sm = ['<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for p, pr in sorted(pages): sm.append(f'<url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>')
sm.append('</urlset>\n'); open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(sm))
ver = CFG.get('google_verification_file', '').strip()
if ver: open(os.path.join(OUT, ver), 'w').write(f'google-site-verification: {ver}\n')
print(f'OK : {len(pages)} pages indexables -> {OUT}  (base {BASE})')
