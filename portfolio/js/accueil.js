/* ==========================================================
   ACCUEIL : preloader → présentation → manifeste → projets
   ========================================================== */
(() => {
  const D = window.PORTFOLIO;
  const projets = D.projets;

  /* Sens de défilement des cartes : 1 = elles arrivent par la droite
     et filent vers la gauche ; -1 = elles se déroulent vers la droite */
  const SENS = 1;

  /* ---------- Cartes projets ---------- */
  const piste = $(".projets__piste");
  piste.innerHTML = projets
    .map(
      (p, i) => `
      <a class="carte" href="projet.html?p=${p.slug}" data-slug="${p.slug}" data-curseur="voir le projet"
         style="--r:${[-3, 2.5, -1.5, 3, -2.5, 1.5][i % 6]}deg">
        <span class="carte__num">0${i + 1}</span>
        <span class="carte__visuel">${visuel(p)}</span>
        <span class="carte__infos">
          <span class="carte__titre">${p.titre}</span>
          <span class="carte__type">${p.type}</span>
        </span>
      </a>`
    )
    .join("");
  $(".cpt-total").textContent = String(projets.length).padStart(2, "0");

  /* ---------- Agrandissement carte → page projet (réf. 12) ---------- */
  $$(".carte").forEach((c) =>
    c.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      const v = $(".carte__visuel", c), r = v.getBoundingClientRect();
      const clone = document.createElement("div");
      clone.className = "agrandi";
      clone.innerHTML = v.innerHTML;
      Object.assign(clone.style, { left: r.left + "px", top: r.top + "px", width: r.width + "px", height: r.height + "px" });
      document.body.append(clone);
      requestAnimationFrame(() =>
        requestAnimationFrame(() => Object.assign(clone.style, { left: 0, top: 0, width: "100vw", height: "100vh", borderRadius: 0 }))
      );
      sessionStorage.setItem("agrandi", c.dataset.slug);
      setTimeout(() => (location.href = c.href), 950);
    })
  );

  /* ---------- Manifeste : découpe en mots ---------- */
  const m = $("[data-mots]");
  let manu = false;
  m.innerHTML = m.textContent
    .trim()
    .split(/\s+/)
    .map((w) => {
      let ouvre = w.startsWith("*"), ferme = w.endsWith("*");
      if (ouvre) manu = true;
      const html = `<span class="mot${manu ? " manu" : ""}">${w.replace(/\*/g, "")}</span>`;
      if (ferme) manu = false;
      return html;
    })
    .join(" ");
  const mots = $$(".mot", m);

  /* ---------- Boucle de scroll ---------- */
  const section = $(".projets"), rond = $(".rond-texte"), cpt = $(".cpt-actuel"), fleur = $("[data-tourne]");
  const cartes = $$(".carte");
  let cible = 0, lisse = 0;

  function mesurer() {
    const r = section.getBoundingClientRect();
    cible = Math.min(1, Math.max(0, -r.top / (r.height - innerHeight)));
  }
  addEventListener("scroll", mesurer, { passive: true });
  addEventListener("resize", mesurer);

  (function boucle() {
    lisse += (cible - lisse) * 0.09;
    const course = piste.scrollWidth - innerWidth;
    const x = SENS === 1 ? -lisse * course : -(1 - lisse) * course;
    piste.style.transform = `translate(${x}px, -46%)`;
    rond.setAttribute("transform", `rotate(${lisse * 360 * SENS} 500 500)`);

    // ondulation légère des cartes autour du centre + carte active
    let meilleur = 0, dist = Infinity;
    cartes.forEach((c, i) => {
      const r = c.getBoundingClientRect();
      const d = (r.left + r.width / 2 - innerWidth / 2) / innerWidth;
      c.style.setProperty("--y", `${Math.abs(d) * 60}px`);
      if (Math.abs(d) < dist) (dist = Math.abs(d)), (meilleur = i);
    });
    cpt.textContent = String(meilleur + 1).padStart(2, "0");

    // mots qui s'allument
    const rm = m.getBoundingClientRect();
    const p = Math.min(1, Math.max(0, (innerHeight * 0.85 - rm.top) / (rm.height + innerHeight * 0.3)));
    const n = Math.floor(p * mots.length);
    mots.forEach((w, i) => w.classList.toggle("allume", i < n));
    fleur.style.transform = `rotate(${scrollY * 0.15}deg)`;

    requestAnimationFrame(boucle);
  })();

  /* ---------- Démarrage ---------- */
  construireNavCote();
  lancerPreloader(() => {
    observerRevelations();
    mesurer();
  });
})();
