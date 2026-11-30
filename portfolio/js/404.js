/* ==========================================================
   404 — page perdue (aussi accessible depuis le menu)
   ========================================================== */
(() => {
  $("#contenu").innerHTML = `
    <section class="perdu">
      <div>
        <div class="perdu__chiffres" aria-label="404">4<img src="assets/svg/fleur.svg" alt="" class="riso" data-tourne>4</div>
        <img class="perdu__perso riso" src="assets/svg/personnage.svg" alt="">
        <span class="main">oups… cette page s'est envolée avec le vent.</span>
        <a class="bouton" href="index.html"><img src="assets/svg/fleche-gauche.svg" alt="">retour à l'accueil</a>
      </div>
    </section>`;

  // Des flèches et des étoiles qui fuient la souris
  const zone = $(".perdu");
  const elems = Array.from({ length: 9 }, (_, i) => {
    const img = document.createElement("img");
    img.src = `assets/svg/${["fleche-droite", "fleche-gauche", "etoiles"][i % 3]}.svg`;
    img.className = "perdu__vole riso";
    img.alt = "";
    zone.append(img);
    return { img, x: Math.random() * innerWidth, y: Math.random() * innerHeight, vx: (Math.random() - 0.5) * 1.2, vy: (Math.random() - 0.5) * 1.2, r: Math.random() * 360 };
  });
  let mx = -999, my = -999;
  addEventListener("pointermove", (e) => ((mx = e.clientX), (my = e.clientY)));
  const fleur = $("[data-tourne]");
  (function boucle(t) {
    elems.forEach((o) => {
      const dx = o.x - mx, dy = o.y - my, d = Math.hypot(dx, dy);
      if (d < 160) { o.vx += (dx / d) * 0.6; o.vy += (dy / d) * 0.6; }
      o.vx *= 0.97; o.vy *= 0.97;
      o.vx += (Math.random() - 0.5) * 0.05; o.vy += (Math.random() - 0.5) * 0.05;
      o.x = (o.x + o.vx + innerWidth) % innerWidth;
      o.y = (o.y + o.vy + innerHeight) % innerHeight;
      o.r += o.vx;
      o.img.style.transform = `translate(${o.x}px, ${o.y}px) rotate(${o.r}deg)`;
    });
    fleur.style.transform = `rotate(${(t || 0) * 0.05}deg)`;
    requestAnimationFrame(boucle);
  })();
})();
