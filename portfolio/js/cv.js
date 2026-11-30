/* ==========================================================
   CV — remplace les lignes par ton vrai parcours
   Dépose ton PDF dans assets/cv.pdf pour activer le bouton.
   ========================================================== */
(() => {
  const D = window.PORTFOLIO;
  const rubriques = [
    {
      titre: "Expérience",
      lignes: [
        ["2024 — auj.", "Graphiste en alternance", "Ministère des armées — communication interne, print & digital"],
        ["été 2024", "Stage — à compléter", "Studio / agence, ville"],
      ],
    },
    {
      titre: "Formation",
      lignes: [
        ["2023 — 2026", "Bachelor design graphique", "3e année — école, ville"],
        ["2023", "Baccalauréat — à compléter", "Lycée, ville"],
      ],
    },
    {
      titre: "Compétences",
      lignes: [
        ["création", "Identité visuelle, édition, illustration vectorielle", "Typographie, packaging, risographie, motion"],
        ["logiciels", "Illustrator, InDesign, Photoshop", "After Effects, Figma, Procreate"],
        ["langues", "Français — langue maternelle", "Anglais — à compléter"],
      ],
    },
  ];

  $("#contenu").innerHTML = `
    <section class="cv">
      <div class="cv__entete">
        <h1 class="titre-xxl"><span class="ligne"><span>Mon <span class="italique">CV</span></span></span></h1>
        <a class="cv__telecharger" href="assets/cv.pdf" download data-curseur="télécharger">télécharger le PDF <img src="assets/svg/fleche-droite.svg" alt="" style="width:22px;filter:brightness(0) invert(1);transform:rotate(90deg)"></a>
      </div>
      ${rubriques
        .map(
          (r) => `
        <div class="cv__rubrique apparait">
          <h2 class="titre-l">${r.titre}</h2>
          <div>${r.lignes
            .map(([d, p, l]) => `<div class="cv__ligne"><span class="cv__date">${d}</span><div><p class="cv__poste">${p}</p><p class="cv__lieu">${l}</p></div></div>`)
            .join("")}</div>
        </div>`
        )
        .join("")}
      <div class="cv__rubrique apparait">
        <h2 class="titre-l">Contact</h2>
        <div><a class="cv__poste roule" href="mailto:${D.email}">${D.email}</a></div>
      </div>
    </section>
    ${piedDePage()}`;
  preparerRoule();
  observerRevelations();
})();
