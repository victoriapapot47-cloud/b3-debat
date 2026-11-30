/* ==========================================================
   ABOUT (réf. 10) : illustration collante qui réagit au scroll
   ========================================================== */
(() => {
  const D = window.PORTFOLIO;
  const blocs = [
    {
      id: "moi", titre: "Qui je suis", bulle: "enchantée !",
      html: `<p class="texte">Je m'appelle Victoria, je suis en 3e année de bachelor design graphique. Je dessine des formes simples, un peu bancales, toujours bleues — et j'aime quand une image garde la trace de la main qui l'a faite.</p>`,
    },
    {
      id: "alternance", titre: "Mon alternance", bulle: "au boulot !",
      html: `<p class="texte">En parallèle de mes études, je suis graphiste en alternance au ministère des armées : communication interne, supports imprimés, déclinaisons numériques. Une école de rigueur, de délais et de chartes à respecter.</p>`,
    },
    {
      id: "pratique", titre: "Ce que je fais", bulle: "j'adore ça",
      html: `<ul class="a-liste">${["identité visuelle", "édition", "illustration", "typographie", "packaging", "risographie", "motion"].map((t, i) => `<li style="--r:${[-3, 2, -1, 3, -2, 1, -3][i]}deg">${t}</li>`).join("")}</ul>`,
    },
    {
      id: "outils", titre: "Mes outils", bulle: "+ un crayon",
      html: `<ul class="a-liste">${["Illustrator", "InDesign", "Photoshop", "After Effects", "Figma", "Procreate", "carnet & feutres"].map((t, i) => `<li style="--r:${[2, -2, 1, -3, 3, -1, 2][i]}deg">${t}</li>`).join("")}</ul>`,
    },
    {
      id: "ecrire", titre: "On se parle ?", bulle: "écris-moi !",
      html: `<p class="texte">Je cherche à rencontrer des studios et des équipes qui aiment l'image autant que moi.</p><a class="bouton" href="mailto:${D.email}" data-curseur="écrire">${D.email}</a>`,
    },
  ];

  $("#contenu").innerHTML = `
    <div class="a-scene">
      <div class="a-illu" aria-hidden="true">
        <div class="a-illu__cadre">
          <span class="a-illu__bulle">${blocs[0].bulle}</span>
          <img class="deco deco--logo riso" src="assets/svg/logo.svg" alt="">
          <img class="perso riso" src="assets/svg/personnage.svg" alt="">
          <img class="deco deco--etoiles riso" src="assets/svg/etoiles.svg" alt="">
          <img class="deco deco--fleur riso" src="assets/svg/fleur.svg" alt="">
          <img class="deco deco--fleche riso" src="assets/svg/fleche-droite.svg" alt="">
        </div>
      </div>
      <div class="a-textes">
        <h1 class="titre-xxl" style="margin-bottom:10vh"><span class="ligne"><span>À propos</span></span><span class="ligne"><span class="italique">de moi.</span></span></h1>
        ${blocs
          .map(
            (b, k) => `
          <section class="a-bloc" id="${b.id}" data-section="${b.titre}">
            <span class="num">0${k + 1}</span>
            <h2 class="titre-l"><span class="ligne"><span>${b.titre}</span></span></h2>
            <div class="apparait">${b.html}</div>
          </section>`
          )
          .join("")}
      </div>
    </div>
    ${piedDePage()}`;

  preparerRoule();
  observerRevelations();
  construireNavCote();

  const perso = $(".a-illu .perso"), bulle = $(".a-illu__bulle");
  const deco = { e: $(".deco--etoiles"), f: $(".deco--fleur"), a: $(".deco--fleche"), l: $(".deco--logo") };
  const sections = $$(".a-bloc");
  let lisse = 0, courant = 0;
  (function boucle() {
    const h = document.documentElement.scrollHeight - innerHeight;
    lisse += ((h > 0 ? scrollY / h : 0) - lisse) * 0.1;
    const t = lisse * Math.PI * 4;
    perso.style.transform = `rotate(${Math.sin(t) * 6}deg) translateY(${Math.sin(t * 2) * 10}px)`;
    deco.e.style.transform = `rotate(${lisse * 540}deg) scale(${0.8 + Math.sin(t) * 0.2})`;
    deco.f.style.transform = `rotate(${-lisse * 720}deg) translateY(${Math.cos(t) * 30}px)`;
    deco.a.style.transform = `translateX(${Math.sin(t * 1.5) * 24}px) rotate(${Math.sin(t) * 20}deg)`;
    deco.l.style.transform = `scale(${0.6 + lisse * 0.6}) rotate(${lisse * 90}deg)`;
    deco.l.style.opacity = 0.15 + lisse * 0.5;
    let idx = 0;
    sections.forEach((s, k) => s.getBoundingClientRect().top < innerHeight * 0.55 && (idx = k));
    if (idx !== courant) {
      courant = idx;
      bulle.style.opacity = 0;
      setTimeout(() => { bulle.textContent = blocs[idx].bulle; bulle.style.opacity = 1; }, 200);
    }
    requestAnimationFrame(boucle);
  })();
})();
