/* ==========================================================
   PAGE PROJET (réf. 4 : mise en page / réf. 9 : progression
   cliquable sur le côté / réf. 12 : arrivée agrandie)
   ========================================================== */
(() => {
  const D = window.PORTFOLIO;
  const slug = new URLSearchParams(location.search).get("p");
  const i = Math.max(0, D.projets.findIndex((p) => p.slug === slug));
  const p = D.projets[i];
  const suivant = D.projets[(i + 1) % D.projets.length];
  const autres = D.projets.filter((x) => x !== p).slice(0, 3);
  const S = D.sectionsProjet;
  document.title = `${p.titre} — ${D.nom}`;

  const lorem =
    "Texte à venir : explique ici la demande, ta démarche, tes choix graphiques et ce que tu as appris. Deux ou trois phrases suffisent par étape, les images parlent pour toi.";
  const grilles = ["p-images--1", "p-images--2", "p-images--3", "p-images--decale", "p-images--1"];
  const nbImages = [1, 2, 3, 3, 1];

  $("#contenu").innerHTML = `
    <header class="p-hero">
      <a class="p-hero__retour" href="index.html#projets"><img src="assets/svg/fleche-gauche.svg" alt="">retour aux projets</a>
      <span class="p-hero__type">${p.type}</span>
      <h1 class="titre-xxl"><span class="ligne"><span>${p.titre}</span></span></h1>
      <div class="p-hero__grille apparait">
        <div><span class="etiquette">Année</span><p>${p.annee}</p></div>
        <div><span class="etiquette">Contexte</span><p>${p.contexte}</p></div>
        <div><span class="etiquette">Outils</span><p>${p.outils}</p></div>
        <div><span class="etiquette">En bref</span><p>${p.resume}</p></div>
      </div>
    </header>
    <div class="p-couverture">${visuel(p, 0)}</div>

    ${S.map(
      (s, k) => `
      <section class="p-bloc" id="${s.id}" data-etape="${s.titre}">
        <div class="p-bloc__entete">
          <h2 class="titre-l"><span class="num">étape 0${k + 1}</span><span class="ligne"><span>${s.titre}</span></span></h2>
          <p class="texte apparait">${k === 0 ? p.resume + " " : ""}${lorem}</p>
        </div>
        <div class="p-images ${grilles[k]}">
          ${Array.from({ length: nbImages[k] }, (_, j) => `<div class="apparait">${visuel(p, k + j + 1)}</div>`).join("")}
        </div>
      </section>
      ${k === 2 ? `<blockquote class="p-citation apparait">« Une phrase forte sur l'intention du projet. »<span class="main">— une note manuscrite pour l'humain derrière</span></blockquote>` : ""}`
    ).join("")}

    <section class="p-suite" id="autres">
      <span class="main" style="font-size:30px">tu veux voir autre chose ?</span>
      <h2 class="titre-xl"><span class="ligne"><span>Autres <span class="italique">projets</span></span></span></h2>
      <div class="p-suite__grille">
        ${autres
          .map(
            (a, k) => `
          <a class="carte apparait" href="projet.html?p=${a.slug}" data-curseur="voir" style="--r:${[-2, 1.5, -1][k]}deg">
            <span class="carte__visuel">${visuel(a)}</span>
            <span class="carte__infos"><span class="carte__titre">${a.titre}</span><span class="carte__type">${a.type}</span></span>
          </a>`
          )
          .join("")}
      </div>
      <a class="p-suivant" href="projet.html?p=${suivant.slug}" data-curseur="suivant">
        <span><span class="main" style="font-size:28px">projet suivant</span><span class="titre-xl" style="display:block">${suivant.titre}</span></span>
        <img src="assets/svg/fleche-droite.svg" alt="" class="riso">
      </a>
    </section>
    ${piedDePage()}`;

  /* ---------- Progression latérale cliquable ---------- */
  const prog = document.createElement("nav");
  prog.className = "progression";
  prog.setAttribute("aria-label", "Étapes du projet");
  prog.innerHTML = `<div class="progression__barre"><i></i></div><ol>${S.map((s) => `<li><a href="#${s.id}">${s.titre}</a></li>`).join("")}<li><a href="#autres">Autres projets</a></li></ol>`;
  document.body.append(prog);
  const barre = $(".progression__barre i"), liens = $$("a", prog);
  const blocs = [...S.map((s) => $("#" + s.id)), $("#autres")];
  const titre = document.createElement("div");
  titre.className = "titre-cote";
  titre.innerHTML = `<span>${p.titre}</span>`;
  document.body.append(titre);

  const maj = () => {
    const h = document.documentElement.scrollHeight - innerHeight;
    barre.style.setProperty("--p", h > 0 ? scrollY / h : 0);
    let idx = -1;
    blocs.forEach((b, k) => b.getBoundingClientRect().top < innerHeight * 0.5 && (idx = k));
    liens.forEach((l, k) => l.classList.toggle("actif", k === idx));
    const t = idx < 0 ? p.titre : idx < S.length ? S[idx].titre : "à suivre";
    if (titre.firstChild.textContent !== t) titre.firstChild.textContent = t;
  };
  addEventListener("scroll", maj, { passive: true });
  maj();

  preparerRoule();
  observerRevelations();

  /* ---------- Arrivée depuis une carte agrandie ---------- */
  if (sessionStorage.getItem("agrandi") === p.slug) {
    sessionStorage.removeItem("agrandi");
    const couv = $(".p-couverture");
    const clone = document.createElement("div");
    clone.className = "agrandi";
    clone.innerHTML = couv.innerHTML;
    Object.assign(clone.style, { left: 0, top: 0, width: "100vw", height: "100vh", borderRadius: 0, transition: "none" });
    document.body.append(clone);
    couv.style.visibility = "hidden";
    setTimeout(() => {
      const r = couv.getBoundingClientRect();
      clone.style.transition = "";
      Object.assign(clone.style, { left: r.left + "px", top: r.top + "px", width: r.width + "px", height: r.height + "px", borderRadius: "6px" });
      setTimeout(() => { couv.style.visibility = ""; clone.remove(); }, 950);
    }, 200);
  }
})();
