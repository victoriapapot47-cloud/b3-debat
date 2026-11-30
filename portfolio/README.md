# Portfolio — Victoria Papot

Site statique (HTML / CSS / JS sans dépendance). Ouvrir avec un petit serveur local :

```bash
cd portfolio && python3 -m http.server 8000
```

puis http://localhost:8000 (ajouter `?preloader` à l'URL pour revoir le chargement).

## Palette (stricte)
`#0f06a0` bleu · `#0f0f4c` nuit · `#ffffff` blanc

## Typos (Google Fonts, à changer dans `css/style.css` → `:root`)
Instrument Serif (titres) · DM Sans (texte) · Caveat (manuscrit)

## Fichiers
| Fichier | Rôle |
| --- | --- |
| `js/data.js` | **Contenu à éditer** : nom, email, projets (titre, type, année, outils…) |
| `js/main.js` | Commun : filtres riso, grain, curseur, logo central, menu stickers, nav latérale, transitions, preloader |
| `js/accueil.js` | Accueil : manifeste animé, rond qui tourne + cartes projets, agrandissement vers la page projet |
| `js/projet.js` | Page projet (`projet.html?p=slug`) : étapes, progression cliquable, autres projets, projet suivant |
| `js/about.js`, `js/cv.js`, `js/404.js` | Pages About, CV, 404 |
| `assets/svg/` | Identité : logo, fleur, flèches, étoiles, personnage (vectorisés) |
| `assets/textures/` | Grain riso + fibres de papier |

## Références → éléments
1 rond qui tourne · 2 curseur · 3 typo · 4 page projet · 5 preloader · 6/13 textures · 7 texte au scroll + survols ·
8 titres sur les côtés + manuscrit · 9 progression cliquable · 10 about illustré · 11 présentation · 12 agrandissement + logo animé

## Remplacer les visuels
Ajouter `cover: "assets/img/mon-projet.jpg"` à un projet dans `data.js` ; les autres visuels générés
(« visuel à venir ») se remplacent dans `js/projet.js`. Déposer le CV dans `assets/cv.pdf`.
