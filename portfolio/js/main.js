/* ==========================================================
   COMMUN À TOUTES LES PAGES
   textures, filtres riso, curseur, logo central, menu stickers,
   navigation latérale, révélations au scroll, transitions
   ========================================================== */
(() => {
  const D = window.PORTFOLIO;
  const page = document.body.dataset.page || "";
  const A = "assets/svg/";
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const reduit = matchMedia("(prefers-reduced-motion: reduce)").matches;
  window.$ = $; window.$$ = $$;

  /* ---------- Formes (tracés de ton identité) ---------- */
  const FORMES = {
    fleur: {
      vb: "0 0 80.14 80.14",
      d: "M11.81,72.45s14.71-6.97,26.8-31.4c-9.72-6.49-29.29-7.26-35.03,3.52-5.81,10.92-5.55,21.89,8.23,27.89ZM7.69,11.81s6.97,14.71,31.4,26.8c6.49-9.72,7.26-29.29-3.52-35.03C24.66-2.22,13.68-1.97,7.69,11.81ZM68.32,7.69s-14.71,6.97-26.8,31.4c9.72,6.49,29.29,7.26,35.03-3.52,5.81-10.92,5.55-21.89-8.23-27.89ZM72.45,68.32s-6.97-14.71-31.4-26.8c-6.49,9.72-7.26,29.29,3.52,35.03,10.92,5.81,21.89,5.55,27.89-8.23Z",
    },
    flecheD: {
      vb: "0 0 69.06 66.51",
      d: "M.71,64.71c3.83,6.84,32.34-6.66,63.79-25.72,6.38-3.87,5.95-10.01-.61-13.57C24.72,4.16,5.17-3.95.71,1.79c-3.15,4.05,4.35,10.25,18.25,27.48,1.51,1.87,1.68,4.53.36,6.54C8.54,52.2-2.88,58.29.71,64.71Z",
    },
    bulle: {
      vb: "0 0 100 100",
      d: "M50,3C68,2,83,10,92,24C99,36,99,55,94,68C88,84,74,96,55,97C36,99,18,91,9,77C1,64,0,45,6,31C13,15,30,4,50,3Z",
    },
    etiquette: {
      vb: "0 0 100 64",
      d: "M8,6C30,3,68,2,93,5C97,6,98,9,98,13L97,52C97,57,94,59,90,59C64,61,34,62,9,59C5,58,3,56,3,52L2,12C2,8,4,6,8,6Z",
    },
  };
  window.FORMES = FORMES;
  const svgForme = (f, cls = "") =>
    `<svg viewBox="${FORMES[f].vb}" class="${cls}" aria-hidden="true"><path d="${FORMES[f].d}"/></svg>`;
  window.svgForme = svgForme;

  /* ---------- Filtres SVG + textures ---------- */
  document.body.insertAdjacentHTML(
    "afterbegin",
    `<svg width="0" height="0" style="position:absolute" aria-hidden="true">
      <filter id="riso" x="-5%" y="-5%" width="110%" height="110%">
        <feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="3" result="n"/>
        <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -6 4.5" result="trous"/>
        <feComposite in="SourceGraphic" in2="trous" operator="in"/>
      </filter>
      <filter id="riso-doux" x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="9" result="n"/>
        <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -5 3.9" result="trous"/>
        <feComposite in="SourceGraphic" in2="trous" operator="in"/>
      </filter>
      <filter id="riso-blanc" x="-5%" y="-5%" width="110%" height="110%">
        <feTurbulence type="fractalNoise" baseFrequency="1.2" numOctaves="2" seed="5" result="n"/>
        <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -5 3.9" result="trous"/>
        <feComposite in="SourceGraphic" in2="trous" operator="in"/>
      </filter>
      <filter id="tremble" x="-10%" y="-10%" width="120%" height="120%">
        <feTurbulence id="tremble-bruit" type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="1"/>
        <feDisplacementMap in="SourceGraphic" scale="5" xChannelSelector="R" yChannelSelector="G"/>
      </filter>
    </svg>
    <div class="fibres" aria-hidden="true"></div>
    <div class="grain" aria-hidden="true"></div>
    <div class="rideau" aria-hidden="true"></div>`
  );

  // Les contours « tremblent » comme une animation image par image (fait main)
  const bruit = $("#tremble-bruit");
  if (!reduit) {
    let s = 1;
    setInterval(() => bruit.setAttribute("seed", (s = (s % 6) + 1)), 140);
  }

  /* ---------- Logo central cliquable + marque + menu ---------- */
  document.body.insertAdjacentHTML(
    "beforeend",
    `<a class="marque etiquette" href="index.html">${D.nom}</a>
    <a class="logo-central" href="index.html" aria-label="Retour à l'accueil" data-curseur="accueil">
      <img src="${A}logo.svg" alt="" class="riso-doux">
      <span class="logo-central__bulle">accueil !</span>
    </a>
    <button class="bouton-menu" aria-expanded="false" aria-controls="menu">menu</button>
    <nav class="menu" id="menu" aria-label="Menu principal">
      <div class="menu__fond"></div>
      <a class="sticker" href="about.html" style="left:28%;top:36%;width:clamp(170px,22vw,300px);height:clamp(170px,22vw,300px);--r:-8deg;color:var(--bleu)">
        <span class="sticker__forme tremble" style="fill:var(--blanc)">${svgForme("bulle")}</span>
        <span class="sticker__texte">about<small>qui suis-je ?</small></span>
      </a>
      <a class="sticker" href="index.html#projets" style="left:62%;top:30%;width:clamp(200px,26vw,360px);height:clamp(200px,26vw,360px);--r:6deg;color:var(--blanc)">
        <span class="sticker__forme tremble" style="fill:var(--nuit)">${svgForme("fleur")}</span>
        <span class="sticker__texte">projets<small>mes travaux</small></span>
      </a>
      <a class="sticker" href="cv.html" style="left:40%;top:70%;width:clamp(180px,21vw,290px);height:clamp(115px,13.4vw,186px);--r:-4deg;color:var(--bleu)">
        <span class="sticker__forme tremble" style="fill:var(--blanc)">${svgForme("etiquette")}</span>
        <span class="sticker__texte">CV<small>mon parcours</small></span>
      </a>
      <a class="sticker" href="404.html" style="left:75%;top:68%;width:clamp(150px,17vw,240px);height:clamp(145px,16.4vw,232px);--r:12deg;color:var(--bleu)">
        <span class="sticker__forme tremble" style="fill:var(--blanc)">${svgForme("flecheD")}</span>
        <span class="sticker__texte" style="margin-right:22%">404<small>perdu·e ?</small></span>
      </a>
      <p class="menu__note">psst… les stickers se décollent, attrape-les !</p>
      <div class="menu__contact">
        <span class="etiquette">contact</span><br>
        <a href="mailto:${D.email}" class="roule">${D.email}</a>
      </div>
    </nav>
    <div class="curseur cache" aria-hidden="true">
      <div class="curseur__fleur">${svgForme("fleur")}</div>
      <div class="curseur__point"></div>
      <div class="curseur__label"></div>
    </div>`
  );

  const boutonMenu = $(".bouton-menu");
  const basculerMenu = (ouvrir) => {
    const o = ouvrir ?? !document.body.classList.contains("menu-ouvert");
    document.body.classList.toggle("menu-ouvert", o);
    boutonMenu.textContent = o ? "fermer" : "menu";
    boutonMenu.setAttribute("aria-expanded", o);
  };
  boutonMenu.addEventListener("click", () => basculerMenu());
  addEventListener("keydown", (e) => e.key === "Escape" && basculerMenu(false));

  // Stickers déplaçables (un clic sans glisser = navigation)
  $$(".sticker").forEach((st) => {
    let x0, y0, l0, t0, bouge = false;
    st.addEventListener("pointerdown", (e) => {
      bouge = false;
      x0 = e.clientX; y0 = e.clientY;
      l0 = st.offsetLeft; t0 = st.offsetTop;
      st.setPointerCapture(e.pointerId);
      st.classList.add("attrape");
    });
    st.addEventListener("pointermove", (e) => {
      if (!st.classList.contains("attrape")) return;
      const dx = e.clientX - x0, dy = e.clientY - y0;
      if (Math.hypot(dx, dy) > 6) bouge = true;
      if (bouge) { st.style.left = l0 + dx + "px"; st.style.top = t0 + dy + "px"; }
    });
    st.addEventListener("pointerup", () => st.classList.remove("attrape"));
    st.addEventListener("click", (e) => {
      if (bouge) { e.preventDefault(); e.stopImmediatePropagation(); return; }
      basculerMenu(false);
    });
    st.dataset.curseur = "glisse ou clique";
  });

  /* ---------- Curseur personnalisé ---------- */
  const curseur = $(".curseur");
  const fin = matchMedia("(hover: hover) and (pointer: fine)").matches;
  if (fin) {
    document.body.classList.add("has-cursor");
    const label = $(".curseur__label");
    let mx = innerWidth / 2, my = innerHeight / 2, cx = mx, cy = my;
    addEventListener("pointermove", (e) => {
      mx = e.clientX; my = e.clientY;
      curseur.classList.remove("cache");
      const cible = e.target.closest("[data-curseur], a, button");
      const txt = cible?.dataset.curseur;
      curseur.classList.toggle("survol", !!txt);
      curseur.classList.toggle("lien", !txt && !!cible);
      if (txt) label.textContent = txt;
    });
    document.addEventListener("pointerleave", () => curseur.classList.add("cache"));
    addEventListener("pointerdown", () => curseur.classList.add("appui"));
    addEventListener("pointerup", () => curseur.classList.remove("appui"));
    const point = $(".curseur__point");
    (function boucle() {
      cx += (mx - cx) * 0.16; cy += (my - cy) * 0.16;
      curseur.style.transform = `translate(${cx}px, ${cy}px)`;
      point.style.translate = `${mx - cx}px ${my - cy}px`;
      requestAnimationFrame(boucle);
    })();
  }

  /* ---------- Texte qui roule au survol ---------- */
  window.preparerRoule = (racine = document) =>
    $$(".roule", racine).forEach((el) => {
      if (el.dataset.ok) return;
      el.dataset.ok = 1;
      el.setAttribute("aria-label", el.textContent);
      el.innerHTML = [...el.textContent]
        .map((c, i) => `<span class="l" style="--i:${i}" data-l="${c}" aria-hidden="true">${c}</span>`)
        .join("");
    });
  preparerRoule();

  /* ---------- Révélations au scroll ---------- */
  const io = new IntersectionObserver(
    (ents) => ents.forEach((e) => e.isIntersecting && (e.target.classList.add("est-visible"), io.unobserve(e.target))),
    { threshold: 0.15, rootMargin: "0px 0px -8% 0px" }
  );
  window.observerRevelations = (racine = document) =>
    $$(".apparait, .ligne, [data-revele]", racine).forEach((el) => io.observe(el));

  /* ---------- Navigation latérale (titres sur les côtés) ---------- */
  window.construireNavCote = () => {
    const sections = $$("[data-section]");
    if (!sections.length || $(".progression")) return;
    const nav = document.createElement("nav");
    nav.className = "nav-cote";
    nav.setAttribute("aria-label", "Sections de la page");
    nav.innerHTML = sections
      .map((s, i) => `<a href="#${s.id}"><span class="num">0${i + 1}</span><span>${s.dataset.section}</span></a>`)
      .join("");
    const titre = document.createElement("div");
    titre.className = "titre-cote";
    titre.innerHTML = `<span>${sections[0].dataset.section}</span>`;
    document.body.append(nav, titre);
    const liens = $$("a", nav);
    let courant = -1;
    const maj = () => {
      const milieu = innerHeight * 0.5;
      let idx = 0;
      sections.forEach((s, i) => {
        const r = s.getBoundingClientRect();
        const p = Math.min(1, Math.max(0, (milieu - r.top) / r.height));
        liens[i].style.setProperty("--p", 0.35 + p * 0.65);
        if (r.top <= milieu) idx = i;
      });
      if (idx !== courant) {
        courant = idx;
        liens.forEach((l, i) => l.classList.toggle("actif", i === idx));
        document.body.classList.toggle("sur-fonce", sections[idx].hasAttribute("data-fonce"));
        titre.classList.add("change");
        setTimeout(() => {
          titre.firstChild.textContent = sections[idx].dataset.section;
          titre.classList.remove("change");
        }, 250);
      }
    };
    addEventListener("scroll", maj, { passive: true });
    addEventListener("resize", maj);
    maj();
  };

  /* ---------- Visuels riso générés (en attendant tes vrais visuels) ---------- */
  const alea = (graine) => () => ((graine = (graine * 16807) % 2147483647) / 2147483647);
  window.visuel = (projet, variante = 0, legende = true) => {
    if (projet.cover && variante === 0) return `<img class="visuel" src="${projet.cover}" alt="${projet.titre}">`;
    const fond = ["bleu", "nuit", "blanc"][(["bleu", "nuit", "blanc"].indexOf(projet.fond) + variante) % 3];
    const clair = fond !== "blanc";
    const coul = clair ? "var(--blanc)" : "var(--bleu)";
    const r = alea([...projet.slug].reduce((a, c) => a + c.charCodeAt(0), 0) * 31 + variante * 977 + 1);
    const img = (src, style, cls = "riso") =>
      `<img src="${A}${src}" alt="" class="${cls}" style="position:absolute;${style};${clair && src !== "personnage.svg" ? "filter:url(#riso-blanc) brightness(0) invert(1)" : ""}">`;
    let contenu = "";
    const m = projet.motif;
    if (m === "fleur") {
      contenu += img("fleur.svg", `width:${70 + r() * 25}%;left:${-10 + r() * 30}%;top:${10 + r() * 30}%;transform:rotate(${r() * 90}deg)`);
      for (let i = 0; i < 4; i++)
        contenu += img("fleur.svg", `width:${10 + r() * 12}%;left:${r() * 85}%;top:${r() * 85}%;transform:rotate(${r() * 90}deg)`);
    } else if (m === "etoiles") {
      contenu += img("etoiles.svg", `width:${62 + r() * 25}%;left:${5 + r() * 20}%;top:${12 + r() * 25}%;transform:rotate(${r() * 40 - 20}deg)`);
      contenu += img("fleche-gauche.svg", `width:20%;left:${r() * 20}%;bottom:8%`);
    } else if (m === "fleches") {
      for (let y = 0; y < 5; y++)
        for (let x = 0; x < 4; x++)
          contenu += img((x + y) % 2 ? "fleche-gauche.svg" : "fleche-droite.svg", `width:20%;left:${4 + x * 24}%;top:${4 + y * 19 + (x % 2) * 4}%`);
    } else if (m === "logo") {
      contenu += img("logo.svg", `width:${130 + r() * 40}%;left:${-35 - r() * 20}%;top:${25 + r() * 25}%;transform:rotate(${-90 + r() * 30}deg)`);
      contenu += img("fleur.svg", `width:18%;right:8%;top:8%`);
    } else {
      contenu += `<span style="position:absolute;width:78%;aspect-ratio:1;left:11%;top:16%;border-radius:50%;background:${clair ? "var(--blanc)" : "var(--bleu)"};filter:url(#riso-doux)"></span>`;
      contenu += img("personnage.svg", `width:46%;left:27%;top:14%;transform:rotate(${r() * 16 - 8}deg)`);
      contenu += img("etoiles.svg", `width:26%;right:6%;top:6%`);
    }
    return `<span class="visuel visuel--${fond}" style="color:${coul}">${contenu}${
      legende ? `<span class="visuel__legende">visuel à venir</span>` : ""
    }</span>`;
  };

  /* ---------- Transition entre les pages ---------- */
  const rideau = $(".rideau");
  if (sessionStorage.getItem("rideau")) {
    sessionStorage.removeItem("rideau");
    rideau.style.transform = "translateY(0)";
    requestAnimationFrame(() => requestAnimationFrame(() => rideau.classList.add("part")));
  }
  window.allerA = (href) => {
    sessionStorage.setItem("rideau", 1);
    rideau.classList.remove("part");
    rideau.classList.add("monte");
    setTimeout(() => (location.href = href), 650);
  };
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[href]");
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || a.target) return;
    const url = new URL(a.href, location.href);
    if (url.origin !== location.origin || a.href.startsWith("mailto:")) return;
    if (url.pathname === location.pathname && url.hash) {
      e.preventDefault();
      basculerMenu(false);
      $(url.hash)?.scrollIntoView({ behavior: reduit ? "auto" : "smooth" });
      return;
    }
    e.preventDefault();
    allerA(a.href);
  });
  addEventListener("pageshow", (e) => e.persisted && rideau.classList.remove("monte"));

  /* ---------- Preloader (accueil) ---------- */
  window.lancerPreloader = (fini) => {
    const forcer = location.search.includes("preloader");
    if (sessionStorage.getItem("vu") && !forcer) return fini();
    sessionStorage.setItem("vu", 1);
    document.body.classList.add("is-loading");
    document.body.insertAdjacentHTML(
      "beforeend",
      `<div class="preloader" aria-hidden="true">
        <svg class="preloader__fond" viewBox="0 0 100 112" preserveAspectRatio="none"><path d="M0,0H100V100Q50,100,0,100Z"/></svg>
        <div class="preloader__contenu">
          <span class="preloader__nom etiquette">${D.nom} — portfolio</span>
          <img class="preloader__fleur" src="${A}fleur.svg" alt="" style="filter:url(#riso-blanc) brightness(0) invert(1)">
          <span class="preloader__mot">ça arrive, promis…</span>
          <span class="preloader__compteur">0</span>
        </div>
      </div>`
    );
    const pl = $(".preloader"), cpt = $(".preloader__compteur"), chemin = $(".preloader__fond path");
    const mots = ["ça arrive, promis…", "j'encre les formes…", "je cale le bleu…", "presque !"];
    const duree = 2400, t0 = performance.now();
    let pret = false;
    Promise.all([document.fonts.ready, new Promise((r) => (document.readyState === "complete" ? r() : addEventListener("load", r)))]).then(() => (pret = true));
    (function compter(t) {
      let p = Math.min(1, (t - t0) / duree);
      if (!pret) p = Math.min(p, 0.92);
      const v = Math.round((1 - Math.pow(1 - p, 3)) * 100);
      cpt.textContent = v;
      $(".preloader__mot").textContent = mots[Math.min(3, Math.floor(v / 26))];
      if (v < 100) return requestAnimationFrame(compter);
      setTimeout(sortir, 250);
    })(t0);
    function sortir() {
      pl.classList.add("sort");
      const t1 = performance.now(), d = 1100;
      fini();
      (function anim(t) {
        const p = Math.min(1, (t - t1) / d);
        const e = p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
        const bosse = 100 + Math.sin(p * Math.PI) * 12;
        chemin.setAttribute("d", `M0,0H100V100Q50,${bosse},0,100Z`);
        pl.style.transform = `translateY(${-e * 112}%)`;
        if (p < 1) return requestAnimationFrame(anim);
        pl.remove();
        document.body.classList.remove("is-loading");
      })(t1);
    }
  };

  /* ---------- Pied de page ---------- */
  window.piedDePage = () =>
    `<footer class="pied"><span>© ${new Date().getFullYear()} ${D.nom}</span><span class="main" style="font-size:20px">fait main, avec beaucoup de bleu</span><a href="mailto:${D.email}" class="roule">${D.email}</a></footer>`;
})();
