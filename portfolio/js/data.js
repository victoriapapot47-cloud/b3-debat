/* ==========================================================
   DONNÉES DU PORTFOLIO — à modifier librement
   Chaque projet génère une carte (accueil) et une page projet
   (projet.html?p=slug). Remplace `cover` / `images` par tes
   vrais visuels (chemins vers assets/img/...) quand tu les as.
   ========================================================== */

window.PORTFOLIO = {
  nom: "Victoria Papot",
  email: "victoria.ppro24@gmail.com",
  presentation: {
    ligne1: "designer graphique",
    ligne2: "3e année de bachelor",
    ligne3: "alternance graphiste au ministère des armées",
  },

  projets: [
    {
      slug: "identite-festival",
      titre: "Festival Écho",
      type: "Identité visuelle",
      annee: "2026",
      contexte: "Projet d'école — B3",
      outils: "Illustrator, InDesign, risographie",
      resume:
        "Création d'une identité pour un festival de musique indépendante : un système de formes découpées, imprimé en deux passages de riso.",
      motif: "fleur",
      fond: "bleu",
    },
    {
      slug: "edition-carnet",
      titre: "Carnet de bord",
      type: "Édition",
      annee: "2025",
      contexte: "Projet personnel",
      outils: "InDesign, dessin, scan",
      resume:
        "Un carnet illustré à la main, relié en japonaise, qui raconte une année de croquis et de trajets.",
      motif: "etoiles",
      fond: "blanc",
    },
    {
      slug: "campagne-armees",
      titre: "Campagne interne",
      type: "Communication",
      annee: "2026",
      contexte: "Alternance — ministère des armées",
      outils: "Illustrator, Photoshop, After Effects",
      resume:
        "Déclinaison d'une campagne de communication interne : affiches, supports numériques et motion.",
      motif: "fleches",
      fond: "nuit",
    },
    {
      slug: "affiches-typo",
      titre: "Série d'affiches",
      type: "Typographie",
      annee: "2025",
      contexte: "Workshop",
      outils: "Glyphs, Illustrator",
      resume:
        "Une série d'affiches expérimentales autour d'un caractère dessiné pendant un workshop d'une semaine.",
      motif: "logo",
      fond: "blanc",
    },
    {
      slug: "packaging-the",
      titre: "Maison Nuage",
      type: "Packaging",
      annee: "2024",
      contexte: "Projet d'école — B2",
      outils: "Illustrator, Dimension",
      resume:
        "Packaging pour une gamme de thés : illustrations vectorielles texturées, système de couleurs et étiquettes.",
      motif: "fleur",
      fond: "nuit",
    },
    {
      slug: "illustrations",
      titre: "Petits personnages",
      type: "Illustration",
      annee: "2024—2026",
      contexte: "Projet personnel",
      outils: "Illustrator, Procreate",
      resume:
        "Une galerie de personnages vectoriels au grain riso, nés en marge de mes carnets.",
      motif: "personnage",
      fond: "bleu",
    },
  ],

  /* Sections de chaque page projet (communes à tous pour l'instant) */
  sectionsProjet: [
    { id: "contexte", titre: "Contexte" },
    { id: "recherches", titre: "Recherches" },
    { id: "identite", titre: "Création" },
    { id: "declinaisons", titre: "Déclinaisons" },
    { id: "resultat", titre: "Résultat" },
  ],
};
