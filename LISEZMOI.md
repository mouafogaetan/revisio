# Site Révisio (GitHub Pages + SEO)

## Contenu
- `docs/` : le site prêt à publier (67 pages : accueil, classes, matières, 41 pages classe×matière, épreuves/concours, application, parrainage, sitemap.xml, robots.txt).
- `contenu/` : tes JSON de programmes (source des pages).
- `tools/build.py` + `site.config.json` : régénère `docs/` (`python tools/build.py`). Relance après chaque ajout de matière/classe.

## 1. Choisir l'adresse
Dans `site.config.json`, `base_url` doit être l'adresse FINALE du site (avec `/` final), sinon canonical/sitemap seront faux.
- Dépôt `revisio` (nouveau, public) -> `https://mouafogaetan.github.io/revisio/` (valeur actuelle)
- Dépôt nommé `mouafogaetan.github.io` -> `https://mouafogaetan.github.io/` (meilleur : racine du domaine)
Puis `python tools/build.py`.

## 2. Publier
1. Crée le dépôt GitHub (public), pousse tout le dossier.
2. Settings > Pages > Source : "Deploy from a branch" > branche `main`, dossier `/docs`.
3. Attends 1-2 min, ouvre l'adresse.

## 3. Google Search Console
1. https://search.google.com/search-console > Ajouter une propriété > "Préfixe d'URL" > colle `base_url`.
2. Validation : choisis "Balise HTML", copie la valeur de `content="..."`, colle-la dans `google_verification` (site.config.json), relance `python tools/build.py`, republie, puis clique Valider.
   (ou "Fichier HTML" : mets le nom, ex. `google1234abcd.html`, dans `google_verification_file`.)
3. Menu Sitemaps > ajoute `sitemap.xml` > Envoyer.
4. Inspection d'URL : teste l'accueil puis "Demander une indexation" (aussi pour 3-4 pages matières).
5. Indexation complète : quelques jours à quelques semaines.

## 4. À personnaliser
- `whatsapp` dans site.config.json (lien support ; vide = masqué).
- Vérifie le texte de la page "gagner-de-l-argent" (parrainage) : adapte-le à tes vraies règles.
- Pour le référencement : partage le lien (groupes WhatsApp, Facebook, TikTok, établissements), c'est ce qui fait monter le classement.
