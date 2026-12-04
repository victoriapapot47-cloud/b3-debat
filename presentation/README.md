# Le Grand Goûter — vitrine-cube, Promenade Sainte-Catherine (Bordeaux)

Présentation de projet individuel (9 pages, 1920 × 1080) : couverture, sommaire, contexte, concept,
maquette 3D, plan d’implantation, élévations, nomenclature des découpes, montage. Contenu tiré du dossier de
fabrication v5 (version définitive fond violet lilas #DDD5F3) et des rendus 3D.

| Fichier | Rôle |
| --- | --- |
| `Le_Grand_Gouter_vitrine.idml` | **Fichier InDesign éditable** (Fichier > Ouvrir dans InDesign, puis enregistrer en .indd) |
| `Le_Grand_Gouter_apercu.pdf` | Aperçu de la mise en page |
| `Le_Grand_Gouter_apercu_grille.pdf` | Même aperçu avec la grille modulaire visible |
| `Links/` | Images liées (rendus, plans, personnages) — **à garder à côté du fichier IDML** |
| `fonts/` | Polices à installer **avant** d’ouvrir le fichier |
| `build/build.py` | Script qui génère l’IDML et les aperçus |

## Avant d’ouvrir dans InDesign

Les polices viennent d’Adobe Fonts : à l’ouverture, InDesign propose de les **activer** (bouton « Activer » dans
la fenêtre Polices manquantes). Sinon, installer les 4 polices du dossier `fonts/` (double-clic > Installer) :
- **Dela Gothic One** — titres (proche de la typo ronde et massive de la référence)
- **Nunito** Regular / Bold / ExtraBold — textes

Images : si InDesign signale des liens manquants, ouvrir le panneau **Liens**, tout sélectionner, puis
menu du panneau > **Relier au dossier…** et choisir le dossier `Links/`.

## Ce qui est éditable

- **Calques** : `Grille modulaire` (verrouillé, non imprimable), `Textes`, `Illustrations`, `Fond`.
- **Grille** : 12 colonnes × 8 rangées, marges 96 px, gouttières 24 px.
  Les colonnes sont aussi réglées dans Page > Marges et colonnes ; les rangées sont dessinées sur le calque de grille
  (on peut les recréer en repères via Page > Créer des repères : 8 rangées, gouttière 24 px).
- **Styles de paragraphe** : Titre XL, Titre, Titre S, Chapeau, Texte, Texte gras, Légende, Étiquette, Chiffre, Numéro, Folio.
- **Nuancier** : Lilas (#DDD5F3, couleur officielle du fond), Rayure (#E7E0F8), LilasClair, Prune (titres),
  Jaune table (#FFD23F), Or, Bleu, Rose, Vert, Rouille (couleurs des personnages)…
- **Images** : cadres graphiques avec images liées (Fichier > Importer pour remplacer, ou Relier dans le panneau Liens).
- **Tableaux** (positions, éléments du fond, nomenclature des 18 découpes) : blocs de texte natifs, une colonne par bloc.

## Régénérer

```bash
python3 presentation/build/build.py
```

`build/template/` est une base IDML minimale (issue des fichiers de test de SimpleIDML) dont le script réutilise
les ressources par défaut d’InDesign.
