# Promenade Sainte-Catherine — scénographie de vitrine

Présentation de projet individuel (5 pages, 1920 × 1080) : couverture, sommaire, contexte, concept, maquette.

| Fichier | Rôle |
| --- | --- |
| `Promenade_Sainte-Catherine_vitrine.idml` | **Fichier InDesign éditable** (Fichier > Ouvrir dans InDesign, puis enregistrer en .indd) |
| `Promenade_Sainte-Catherine_apercu.pdf` | Aperçu de la mise en page |
| `Promenade_Sainte-Catherine_apercu_grille.pdf` | Même aperçu avec la grille modulaire visible |
| `fonts/` | Polices à installer **avant** d’ouvrir le fichier |
| `build/build.py` | Script qui génère l’IDML et les aperçus |

## Avant d’ouvrir dans InDesign

Les polices viennent d’Adobe Fonts : à l’ouverture, InDesign propose de les **activer** (bouton « Activer » dans
la fenêtre Polices manquantes). Sinon, installer les 4 polices du dossier `fonts/` (double-clic > Installer) :
- **Dela Gothic One** — titres (proche de la typo ronde et massive de la référence)
- **Nunito** Regular / Bold / ExtraBold — textes

## Ce qui est éditable

- **Calques** : `Grille modulaire` (verrouillé, non imprimable), `Textes`, `Illustrations`, `Fond`.
- **Grille** : 12 colonnes × 8 rangées, marges 96 px, gouttières 24 px.
  Les colonnes sont aussi réglées dans Page > Marges et colonnes ; les rangées sont dessinées sur le calque de grille
  (on peut les recréer en repères via Page > Créer des repères : 8 rangées, gouttière 24 px).
- **Styles de paragraphe** : Titre XL, Titre, Titre S, Chapeau, Texte, Texte gras, Légende, Étiquette, Chiffre, Numéro, Folio.
- **Nuancier** : Teal, Orange, Rose, Ciel, Bleu, Jaune, Rouge, Vert, Lilas, Crème…
- **Blocs photo** : cadres graphiques vides (Fichier > Importer, ou glisser une image dedans) ; supprimer
  ensuite la légende « PHOTO » posée dessus (calque Textes).
- **Illustrations** : tous les personnages (fleur, nuage, étoile, cœur, carotte, mannequins) sont des tracés vectoriels
  natifs, regroupés et nommés.

## Régénérer

```bash
python3 presentation/build/build.py
```

`build/template/` est une base IDML minimale (issue des fichiers de test de SimpleIDML) dont le script réutilise
les ressources par défaut d’InDesign.
