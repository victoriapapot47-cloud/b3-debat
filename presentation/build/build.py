"""Génère la présentation « Promenade Sainte-Catherine — scénographie de vitrine ».

Sorties :
  ../Le_Grand_Gouter_vitrine.idml  (InDesign, entièrement éditable)
  preview/*.svg                             (aperçu, rendu ensuite en PDF)

Un seul modèle (pages -> objets) sert aux deux sorties.
Unités : 1 pt InDesign = 1 px (document 1920 x 1080).
"""
import math, os, re, shutil, zipfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080

# ---------------------------------------------------------------- grille
MARGIN, GUT, COLS, ROWS = 96, 24, 12, 8
COLW = (W - 2 * MARGIN - (COLS - 1) * GUT) / COLS   # 122
ROWH = (H - 2 * MARGIN - (ROWS - 1) * GUT) / ROWS   # 90


def cell(c, r, cs=1, rs=1):
    """Module de grille : colonne c, rangée r, sur cs colonnes et rs rangées."""
    x = MARGIN + c * (COLW + GUT)
    y = MARGIN + r * (ROWH + GUT)
    return x, y, cs * COLW + (cs - 1) * GUT, rs * ROWH + (rs - 1) * GUT


# ---------------------------------------------------------------- couleurs
COLORS = {
    "LilasClair": (241, 237, 251), "Lilas": (221, 213, 243), "Rayure": (231, 224, 248),
    "Prune": (61, 44, 110), "Jaune": (255, 210, 63), "Rose": (233, 87, 154), "Vert": (107, 143, 78),
    "Bleu": (58, 120, 201), "Orange": (242, 155, 56), "Rouille": (194, 86, 58), "Or": (201, 164, 76),
    "Encre": (30, 27, 46), "Blanc": (255, 255, 255), "Ciel": (126, 202, 240), "Rouge": (232, 42, 48),
    "BleuPale": (206, 233, 245), "Grille": (0, 170, 255),
}

# ---------------------------------------------------------------- styles de paragraphe
#  nom : (police, graisse, corps, interlignage, approche, couleur, alignement)
PSTYLES = {
    "Titre XL": ("Dela Gothic One", "Regular", 190, 190, 30, "Prune", "CenterAlign"),
    "Titre": ("Dela Gothic One", "Regular", 64, 74, 30, "Prune", "LeftAlign"),
    "Titre S": ("Dela Gothic One", "Regular", 30, 36, 20, "Prune", "LeftAlign"),
    "Numero": ("Dela Gothic One", "Regular", 56, 56, 0, "Blanc", "CenterAlign"),
    "Chiffre": ("Dela Gothic One", "Regular", 52, 56, 0, "Orange", "LeftAlign"),
    "Chapeau": ("Nunito", "ExtraBold", 28, 38, 0, "Prune", "LeftAlign"),
    "Texte": ("Nunito", "Regular", 21, 31, 0, "Encre", "LeftAlign"),
    "Texte gras": ("Nunito", "Bold", 21, 31, 0, "Encre", "LeftAlign"),
    "Legende": ("Nunito", "Bold", 17, 23, 0, "Prune", "LeftAlign"),
    "Etiquette": ("Nunito", "ExtraBold", 15, 18, 120, "Prune", "LeftAlign"),
    "Folio": ("Nunito", "ExtraBold", 14, 18, 150, "Prune", "LeftAlign"),
}
FONTS = {
    "Dela Gothic One": [("Regular", "DelaGothicOne-Regular", "TkD-52725-43170c3a55107f8b767fa1c5245e1bebb0da955d")],
    "Nunito": [("Regular", "Nunito-Regular", "TkD-15812-957ba8e7cb1d3083097e8b95a4e6e8814771aff2"),
               ("Bold", "Nunito-Bold", "TkD-15811-56aa87ff89aaf70208314b9baf72f4006444be1a"),
               ("ExtraBold", "Nunito-ExtraBold", "TkD-37501-2d2a72f119a8b6eb9f106a3a2b27144e9e65793b")],
}
CSS_WEIGHT = {"Regular": 400, "Bold": 700, "ExtraBold": 800}


# ---------------------------------------------------------------- géométrie
def P(x, y):
    return (float(x), float(y))


def corner_pts(pts):
    return [(p, p, p) for p in pts]


def rect_pts(x, y, w, h):
    return corner_pts([P(x, y), P(x, y + h), P(x + w, y + h), P(x + w, y)])


K = 0.5522847


def ellipse_pts(cx, cy, rx, ry, rot=0):
    raw = [
        ((cx + rx, cy), (cx + rx, cy - K * ry), (cx + rx, cy + K * ry)),
        ((cx, cy + ry), (cx + K * rx, cy + ry), (cx - K * rx, cy + ry)),
        ((cx - rx, cy), (cx - rx, cy + K * ry), (cx - rx, cy - K * ry)),
        ((cx, cy - ry), (cx - K * rx, cy - ry), (cx + K * rx, cy - ry)),
    ]
    return rotate(raw, cx, cy, rot) if rot else raw


def rotate(pts, cx, cy, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)

    def r(p):
        dx, dy = p[0] - cx, p[1] - cy
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    return [tuple(r(q) for q in t) for t in pts]


def smooth(points, closed=True, t=1.0):
    """Courbe de Catmull-Rom -> points de Bézier (ancre, gauche, droite)."""
    n = len(points)
    out = []
    for i, p in enumerate(points):
        if closed:
            a, b = points[i - 1], points[(i + 1) % n]
        else:
            a = points[max(i - 1, 0)]
            b = points[min(i + 1, n - 1)]
        tx, ty = (b[0] - a[0]) / 6 * t, (b[1] - a[1]) / 6 * t
        out.append((P(*p), P(p[0] - tx, p[1] - ty), P(p[0] + tx, p[1] + ty)))
    return out


# ---------------------------------------------------------------- objets
def shape(kind, pts, fill=None, stroke=None, sw=0, open_=False, name="", radius=0, cap=False):
    return dict(type="shape", kind=kind, pts=pts, fill=fill, stroke=stroke, sw=sw,
                open=open_, name=name, radius=radius, cap=cap)


def rect(x, y, w, h, fill=None, stroke=None, sw=0, radius=0, name="Rectangle"):
    return shape("Rectangle", rect_pts(x, y, w, h), fill, stroke, sw, name=name, radius=radius)


def oval(cx, cy, rx, ry=None, fill=None, stroke=None, sw=0, rot=0, name="Ellipse"):
    return shape("Oval", ellipse_pts(cx, cy, rx, ry if ry is not None else rx, rot), fill, stroke, sw, name=name)


def blob(points, fill, t=1.0, name="Forme"):
    return shape("Polygon", smooth(points, True, t), fill, name=name)


def poly(points, fill=None, stroke=None, sw=0, name="Polygone"):
    return shape("Polygon", corner_pts([P(*p) for p in points]), fill, stroke, sw, name=name)


def line(points, stroke, sw, smooth_=True, name="Ruban", t=1.0):
    pts = smooth(points, False, t) if smooth_ else corner_pts([P(*p) for p in points])
    return shape("GraphicLine", pts, None, stroke, sw, open_=True, name=name, cap=True)


def group(items, name):
    return dict(type="group", items=items, name=name)


def text(x, y, w, h, paras, name="Texte", valign="TopAlign"):
    """paras : liste de (style, texte) ou (style, texte, {surcharges})."""
    norm = []
    for p in paras:
        norm.append((p[0], p[1], p[2] if len(p) > 2 else {}))
    return dict(type="text", x=x, y=y, w=w, h=h, paras=norm, name=name, valign=valign)


# ---------------------------------------------------------------- personnages
def face(cx, cy, s, cheeks=True):
    it = []
    for sx in (-1, 1):
        ex = cx + sx * 0.17 * s
        it.append(oval(ex, cy - 0.04 * s, 0.055 * s, 0.08 * s, fill="Encre", name="Oeil"))
        it.append(oval(ex + 0.018 * s, cy - 0.07 * s, 0.02 * s, fill="Blanc", name="Reflet"))
        if cheeks:
            it.append(oval(cx + sx * 0.3 * s, cy + 0.1 * s, 0.07 * s, 0.045 * s, fill="Rose", name="Joue"))
    it.append(line([(cx - 0.13 * s, cy + 0.1 * s), (cx, cy + 0.2 * s), (cx + 0.13 * s, cy + 0.1 * s)],
                   "Encre", max(2.0, 0.04 * s), name="Sourire"))
    return group(it, "Visage")


def flower(cx, cy, r, col="Orange", n=8, name="Fleur"):
    it = []
    for i in range(n):
        a = 2 * math.pi * i / n
        it.append(oval(cx + 0.62 * r * math.cos(a), cy + 0.62 * r * math.sin(a), 0.4 * r, fill=col, name="Petale"))
    it.append(oval(cx, cy, 0.66 * r, fill=col, name="Coeur de fleur"))
    it.append(face(cx, cy, 0.9 * r))
    return group(it, name)


def cloud(cx, cy, w, col="Ciel", name="Nuage"):
    it = [
        oval(cx - 0.27 * w, cy + 0.04 * w, 0.2 * w, fill=col, name="Bosse"),
        oval(cx + 0.27 * w, cy + 0.04 * w, 0.2 * w, fill=col, name="Bosse"),
        oval(cx - 0.05 * w, cy - 0.1 * w, 0.27 * w, fill=col, name="Bosse"),
        oval(cx + 0.14 * w, cy - 0.04 * w, 0.2 * w, fill=col, name="Bosse"),
        oval(cx, cy + 0.12 * w, 0.42 * w, 0.14 * w, fill=col, name="Base"),
        face(cx, cy + 0.02 * w, 0.42 * w),
    ]
    return group(it, name)


def star(cx, cy, r, col="Jaune", n=7, rot=-90, name="Etoile"):
    pts = []
    for i in range(2 * n):
        rr = r if i % 2 == 0 else 0.56 * r
        a = math.radians(rot) + math.pi * i / n
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return group([blob(pts, col, t=0.55, name="Branches"), face(cx, cy + 0.05 * r, 0.62 * r)], name)


def heart(cx, cy, s, col="Rouge", rot=0, name="Coeur"):
    pts = []
    for i in range(24):
        t = 2 * math.pi * i / 24
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 34, cy + y * s / 34))
    b = blob(pts, col, name="Forme coeur")
    if rot:
        b["pts"] = rotate(b["pts"], cx, cy, rot)
    return group([b, face(cx, cy - 0.04 * s, 0.5 * s)], name)


def carrot(cx, cy, h, col="Orange", leaf="Lilas", name="Carotte"):
    it = []
    for ang, dx in ((-28, -0.07), (0, 0), (28, 0.07)):
        it.append(oval(cx + dx * h, cy - 0.42 * h, 0.05 * h, 0.15 * h, fill=leaf, rot=ang, name="Fane"))
    body = [(cx - 0.24 * h, cy - 0.3 * h), (cx, cy - 0.34 * h), (cx + 0.24 * h, cy - 0.3 * h),
            (cx + 0.15 * h, cy + 0.12 * h), (cx + 0.02 * h, cy + 0.5 * h), (cx - 0.12 * h, cy + 0.14 * h)]
    it.append(blob(body, col, t=0.8, name="Corps"))
    it.append(face(cx, cy - 0.12 * h, 0.34 * h))
    return group(it, name)


def confetti(spec):
    return group([oval(x, y, r, fill=c, name="Confetti") for x, y, r, c in spec], "Confettis")


def kid(cx, foot, hgt, shirt, motif, pants="Bleu", name="Mannequin enfant"):
    """Silhouette stylisée de mannequin enfant (bois) habillé."""
    s = hgt
    it = []
    for sx in (-1, 1):
        it.append(rect(cx + sx * 0.06 * s - 0.045 * s, foot - 0.45 * s, 0.09 * s, 0.45 * s,
                       fill=pants, radius=0.03 * s, name="Jambe"))
    it.append(rect(cx - 0.16 * s, foot - 0.52 * s, 0.32 * s, 0.14 * s, fill=pants, radius=0.03 * s, name="Bassin"))
    top = foot - 0.8 * s
    tee = [(cx - 0.15 * s, top), (cx - 0.3 * s, top + 0.1 * s), (cx - 0.24 * s, top + 0.17 * s),
           (cx - 0.16 * s, top + 0.13 * s), (cx - 0.16 * s, top + 0.38 * s), (cx + 0.16 * s, top + 0.38 * s),
           (cx + 0.16 * s, top + 0.13 * s), (cx + 0.24 * s, top + 0.17 * s), (cx + 0.3 * s, top + 0.1 * s),
           (cx + 0.15 * s, top)]
    it.append(poly(tee, fill=shirt, name="T-shirt"))
    it.append(oval(cx, foot - 0.88 * s, 0.1 * s, 0.11 * s, fill="Bois", name="Tete"))
    it.append(rect(cx - 0.025 * s, top - 0.04 * s, 0.05 * s, 0.05 * s, fill="Bois", name="Cou"))
    if motif == "fleur":
        it.append(flower(cx, top + 0.22 * s, 0.075 * s, "Orange"))
    elif motif == "coeur":
        it.append(heart(cx, top + 0.22 * s, 0.13 * s, "Rouge"))
    else:
        it.append(star(cx, top + 0.22 * s, 0.085 * s, "Jaune"))
    return group(it, name)


# ---------------------------------------------------------------- éléments communs
def background(col="LilasClair"):
    return rect(0, 0, W, H, fill=col, name="Fond de page")


def folio(num, label):
    x, y, w, h = cell(0, 7, 6, 1)
    x2, _, w2, _ = cell(9, 7, 3, 1)
    yy = H - 60
    return [
        text(x, yy, w, 24, [("Folio", "LE GRAND GOÛTER — PROMENADE SAINTE-CATHERINE, BORDEAUX")], name="Folio gauche"),
        text(x2, yy, w2, 24, [("Folio", f"{num:02d} — {label.upper()}", {"Justification": "RightAlign"})],
             name="Folio droit"),
    ]


def grid_layer():
    items = []
    for c in range(COLS):
        for r in range(ROWS):
            x, y, w, h = cell(c, r)
            items.append(rect(x, y, w, h, stroke="Grille", sw=0.75, name=f"Module C{c+1} R{r+1}"))
    items.append(rect(MARGIN, MARGIN, W - 2 * MARGIN, H - 2 * MARGIN, stroke="Rose", sw=1, name="Marges"))
    return [group(items, "Grille modulaire 12 x 8")]


# ================================================================ PAGES — LE GRAND GOÛTER
LINKS = os.path.join(HERE, "..", "Links")


def img_size(fn):
    from PIL import Image as _I
    with _I.open(os.path.join(LINKS, fn)) as im:
        return im.size


def image(x, y, w, h, fn, fit="fill", radius=0, fill=None, name=None, oval_=False, anchor=0.5):
    """Bloc image InDesign (cadre graphique + image liée dans Links/)."""
    iw, ih = img_size(fn)
    if oval_:
        it = oval(x + w / 2, y + h / 2, w / 2, h / 2, fill=fill, name=name or fn)
    else:
        it = rect(x, y, w, h, fill=fill, radius=radius, name=name or fn)
    it["graphic"] = True
    it["image"] = dict(file=fn, iw=iw, ih=ih, fit=fit, box=(x, y, w, h), anchor=anchor)
    return it


def stripes(x, y, w, h, name="Rayures du fond"):
    """Rayures verticales du fond imprimé (9 cm / pas 20 cm), ramenées à l'échelle de la page."""
    items = [rect(x, y, w, h, fill="Lilas", name="Fond violet lilas")]
    sx = x
    while sx < x + w:
        items.append(rect(sx, y, min(18, x + w - sx), h, fill="Rayure", name="Rayure"))
        sx += 40
    return group(items, name)


def dots(spec):
    return group([oval(x, y, r, fill=c, name="Pastille") for x, y, r, c in spec], "Pastilles")


def caption(x, y, w, txt_, col="Prune", align="LeftAlign"):
    return text(x, y, w, 24, [("Etiquette", txt_, {"FillColor": col, "PointSize": 12, "Justification": align})],
                name=f"Légende — {txt_[:30]}")


def lines_frame(x, y, w, h, rows, name, size=17, lead=None, col=None, bold_first=False, space=0):
    lead = lead or size + 7
    paras = []
    for i, r in enumerate(rows):
        ov = {"PointSize": size, "Leading": lead}
        if col:
            ov["FillColor"] = col
        if space and i:
            ov["SpaceBefore"] = space
        paras.append(("Texte gras" if (bold_first and i == 0) else "Texte", r, ov))
    return text(x, y, w, h, paras, name=name)


CAST = [("P01", "Poisson", "P01_poisson.jpg", "Bleu", "60,9 × 187,9 cm"),
        ("P02", "Girafe", "P02_girafe.jpg", "Jaune", "101,8 × 187,9 cm"),
        ("P03", "Flamant", "P03_flamant.jpg", "Rose", "83,1 × 182,9 cm"),
        ("P04", "Crocodile", "P04_crocodile.jpg", "Vert", "86,1 × 180,9 cm"),
        ("P05", "Tigrou", "P05_tigrou.jpg", "Rouille", "58,3 × 64,9 cm")]


def page_cover():
    bg, ill, txt = [background()], [], []
    x, y, w, h = cell(7, 0, 5, 8)
    bg.append(stripes(x - 24, 0, W - x + 24, H))
    ill.append(image(x, y, w, h, "rendu_complet.jpg", radius=40, name="Rendu — vue complète"))
    ill.append(oval(x - 10, y + h - 60, 70, fill="Jaune", name="Pastille jaune table"))
    tx, ty, tw, th = cell(0, 0, 7, 1)
    txt.append(text(tx, ty + 6, tw, 30, [("Etiquette", "VITRINE-CUBE · PROMENADE SAINTE-CATHERINE · BORDEAUX",
                                          {"FillColor": "Rose"})], name="Surtitre"))
    tx, ty, tw, th = cell(0, 1, 7, 3)
    txt.append(text(tx, ty - 10, tw, th + 20, [("Titre XL", "LE GRAND GOÛTER",
                                                {"Justification": "LeftAlign", "PointSize": 136, "Leading": 140})],
                    name="Titre", valign="CenterAlign"))
    tx, ty, tw, th = cell(0, 4, 6, 1)
    txt.append(text(tx, ty + 10, tw, th + 20, [("Chapeau", "Une table de goûter, quatre personnages adultes et "
                                                           "un enfant. Crêpes, galette et boissons, en vitrine.")],
                    name="Chapeau"))
    for i, (pid, nom, fn, col, _) in enumerate(CAST):
        cx = MARGIN + 75 + i * 165
        cy = cell(0, 6)[1] + 30
        ill.append(oval(cx, cy, 78, fill=col, name=f"Anneau {nom}"))
        ill.append(image(cx - 70, cy - 70, 140, 140, fn, oval_=True, name=f"Portrait {nom}"))
        txt.append(caption(cx - 75, cy + 86, 150, nom.upper(), align="CenterAlign"))
    tx, ty, tw, th = cell(0, 7, 6, 1)
    txt.append(text(tx, ty + 58, tw, 30, [("Folio", "PROJET DE SCÉNOGRAPHIE · B3 · DÉCEMBRE 2026")],
                    name="Mention projet"))
    ill.append(dots([(cell(6, 0)[0] + 40, 160, 12, "Jaune"), (cell(5, 3)[0] + 60, 520, 9, "Bleu"),
                     (cell(6, 5)[0] + 30, 700, 11, "Rose"), (40, 990, 8, "Vert")]))
    return bg, ill, txt


def page_sommaire():
    bg, ill, txt = [background()], [], []
    x, y, w, h = cell(0, 0, 5, 8)
    bg.append(stripes(0, 0, x + w + 48, H))
    ill.append(image(x, y, w, h, "rendu_face.jpg", radius=40, name="Rendu — vue de face"))
    tx, ty, tw, th = cell(6, 0, 6, 1)
    txt.append(text(tx, ty, tw, th + 20, [("Titre", "SOMMAIRE", {"PointSize": 72, "Leading": 80})], name="Titre"))
    entries = [("01", "Contexte", "La Promenade Sainte-Catherine et sa vitrine-cube.", "Rose", "P. 03"),
               ("02", "Concept", "Le Grand Goûter : la scène, les personnages, la palette.", "Jaune", "P. 04"),
               ("03", "Maquette", "Rendus 3D, plan d’implantation, élévations.", "Bleu", "P. 05 — 07"),
               ("04", "Fabrication", "Nomenclature des découpes, montage, points à vérifier.", "Vert", "P. 08 — 09")]
    step = 188
    y0 = cell(6, 1)[1] + 10
    for i, (num, title, desc, col, page) in enumerate(entries):
        yy = y0 + i * step
        cx = cell(6, 0)[0] + 72
        ill.append(oval(cx, yy + 70, 66, fill=col, name=f"Pastille {num}"))
        txt.append(text(cx - 70, yy + 36, 140, 70, [("Numero", num, {"PointSize": 46, "Leading": 50,
                                                                    "FillColor": "Prune" if col == "Jaune" else "Blanc"})],
                        name=f"Numéro {num}", valign="CenterAlign"))
        ex = cell(7, 0)[0] + 40
        ew = cell(11, 0)[0] + COLW - ex
        txt.append(text(ex, yy + 22, ew, 120, [("Titre", title.upper(), {"PointSize": 42, "Leading": 50}),
                                               ("Texte", desc)], name=f"Entrée {title}"))
        txt.append(text(ex, yy + 30, ew, 30, [("Folio", page, {"Justification": "RightAlign", "FillColor": "Prune"})],
                        name=f"Pages {title}"))
        if i < len(entries) - 1:
            ill.append(rect(cell(6, 0)[0], yy + step - 22, cell(11, 0)[0] + COLW - cell(6, 0)[0], 2, fill="Prune",
                            name="Filet"))
    return bg, ill, txt


def page_contexte():
    bg, ill, txt = [background()], [], []
    x, y, w, h = cell(7, 0, 5, 8)
    bg.append(stripes(x - 24, 0, W - x + 24, H))
    ill.append(image(x, y, w, h, "rendu_rue.jpg", radius=40, name="Rendu intégré à la photo de la rue"))
    txt.append(caption(x + 24, y + h - 40, w - 48, "RENDU INTÉGRÉ À LA PHOTO DE LA VITRINE — NON CONTRACTUEL",
                       col="Blanc"))
    tx, ty, tw, th = cell(0, 0, 7, 2)
    txt.append(text(tx, ty, tw, th, [("Etiquette", "01 — CONTEXTE", {"FillColor": "Rose"}),
                                     ("Titre", "UNE VITRINE-CUBE EN PLEINE RUE", {"PointSize": 54, "Leading": 62})],
                    name="Titre"))
    tx, ty, tw, th = cell(0, 2, 6, 2)
    txt.append(text(tx, ty - 10, tw, th + 30, [
        ("Texte", "La Promenade Sainte-Catherine est un centre commercial à ciel ouvert, au cœur de Bordeaux, "
                  "entre la rue Sainte-Catherine et la rue de la Porte-Dijeaux."),
        ("Texte", "Sa vitrine-cube, à l’entrée rue de la Porte-Dijeaux, est une structure vitrée existante, "
                  "transparente sur les côtés et conçue pour être vue de face depuis la rue. Elle ne se modifie "
                  "pas : on l’habille.", {"SpaceBefore": 12}),
    ], name="Texte contexte"))
    keys = [("7,50 M", "de hauteur sous structure"), ("3,50 × 2,46", "mètres d’emprise au sol"),
            ("Ø 1,70 M", "logo PS doré conservé")]
    for i, (k, d) in enumerate(keys):
        kx, ky, kw, kh = cell(2 * i, 4, 2, 1)
        txt.append(text(kx, ky + 10, kw + 10, kh + 20, [("Chiffre", k, {"PointSize": 34, "Leading": 40,
                                                                         "FillColor": "Rose"}),
                                                        ("Legende", d)], name=f"Chiffre-clé {i+1}"))
    bx, by, bw, bh = cell(0, 5, 6, 3)
    ill.append(rect(bx, by + 10, bw, bh - 10, fill="Blanc", radius=28, name="Encadré vitrine existante"))
    txt.append(text(bx + 30, by + 30, bw - 60, 30, [("Etiquette", "LA VITRINE EXISTANTE — À NE PAS MODIFIER",
                                                     {"FillColor": "Prune"})], name="Titre encadré"))
    specs = [("Dimensions", "3,50 × 2,46 × 7,50 m (à confirmer par relevé)"),
             ("Plancher", "≈ 0,28 m au-dessus du trottoir"),
             ("Façade", "3 travées, montants à x = ± 0,583 m, traverse ≈ 3,78 m"),
             ("Côtés", "gauche et droit vitrés, transparents, sans habillage"),
             ("Logo PS", "anneau doré Ø 1,70 m, centre ≈ 2,79 m, conservé")]
    txt.append(lines_frame(bx + 30, by + 66, 170, bh - 80, [s[0] for s in specs], "Specs — libellés", size=17,
                           lead=30, col="Rose"))
    txt.append(lines_frame(bx + 200, by + 66, bw - 230, bh - 80, [s[1] for s in specs], "Specs — valeurs",
                           size=17, lead=30))
    return bg, ill, txt


def page_concept():
    bg, ill, txt = [background()], [], []
    tx, ty, tw, th = cell(0, 0, 9, 1)
    txt.append(text(tx, ty, tw, th + 30, [("Etiquette", "02 — CONCEPT", {"FillColor": "Rose"}),
                                          ("Titre", "LE GRAND GOÛTER", {"PointSize": 66, "Leading": 76})],
                    name="Titre"))
    tx, ty, tw, th = cell(0, 1, 8, 1)
    txt.append(text(tx, ty + 20, tw, th + 50, [
        ("Chapeau", "Une table de goûter autour de laquelle se retrouvent quatre personnages adultes et un "
                    "enfant : crêpes, galette, boissons. Une scène de salon, vue de face depuis la rue.")],
                    name="Chapeau"))
    # casting
    cy = cell(0, 3)[1] + 70
    span = cell(8, 0)[0] + COLW - MARGIN
    for i, (pid, nom, fn, col, dim) in enumerate(CAST):
        cx = MARGIN + span / 10 + i * span / 5
        ill.append(oval(cx, cy, 92, fill=col, name=f"Anneau {nom}"))
        ill.append(image(cx - 82, cy - 82, 164, 164, fn, oval_=True, name=f"Portrait {nom}"))
        txt.append(text(cx - 110, cy + 100, 220, 60, [
            ("Legende", f"{pid}  {nom.upper()}", {"Justification": "CenterAlign"}),
            ("Texte", dim + (" · enfant" if pid == "P05" else ""), {"PointSize": 14, "Leading": 18,
                                                                    "Justification": "CenterAlign"})],
                        name=f"Nom {nom}"))
    pillars = [("SCÈNE DE FACE", "Pensée pour le regard du passant, depuis le trottoir : tout est lisible de face."),
               ("2D + 1 VOLUME", "Seule la table est en volume. Le reste : des découpes illustrées tenues par "
                                 "une béquille."),
               ("DÉCOR SUR 7 M", "Un fond imprimé sur toute la hauteur : cheminée, horloge, plantes, cadres.")]
    for i, (t, d) in enumerate(pillars):
        px, py, pw, ph = cell(3 * i, 6, 3, 2)
        ill.append(rect(px, py - 6, 60, 8, fill=["Rose", "Jaune", "Bleu"][i], radius=4, name="Repère pilier"))
        txt.append(text(px, py + 14, pw - 10, ph - 10, [("Titre S", t, {"PointSize": 26, "Leading": 32}),
                                                        ("Texte", d, {"SpaceBefore": 6, "PointSize": 18,
                                                                      "Leading": 26})], name=f"Pilier {t.lower()}"))
    # charte
    x, y, w, h = cell(9, 0, 3, 8)
    bg.append(rect(x - 30, 0, W - x + 30, H, fill="Lilas", name="Panneau charte"))
    txt.append(text(x, y, w, 30, [("Etiquette", "PALETTE")], name="Titre palette"))
    sw = [("Lilas", "#DDD5F3"), ("Rayure", "#E7E0F8"), ("Jaune", "#FFD23F"), ("Or", "LOGO"),
          ("Bleu", "P01"), ("Rose", "P03"), ("Vert", "P04"), ("Rouille", "P05")]
    for i, (c, lab) in enumerate(sw):
        cx = x + 45 + (i % 4) * 100
        cy2 = y + 90 + (i // 4) * 120
        ill.append(oval(cx, cy2, 38, fill=c, stroke="Prune" if c in ("Lilas", "Rayure") else None,
                        sw=1.5 if c in ("Lilas", "Rayure") else 0, name=f"Pastille {c}"))
        txt.append(text(cx - 50, cy2 + 44, 100, 40, [("Etiquette", f"{c.upper()} {lab}",
                                                       {"Justification": "CenterAlign", "PointSize": 10,
                                                        "Leading": 13})], name=f"Nom {c}"))
    ty2 = y + 360
    txt.append(text(x, ty2, w, 30, [("Etiquette", "TYPOGRAPHIE")], name="Titre typographie"))
    txt.append(text(x, ty2 + 40, w, 210, [
        ("Titre", "Aa", {"PointSize": 88, "Leading": 96}),
        ("Legende", "Dela Gothic One — titres"),
        ("Texte", "Ronde et massive, comme la référence.", {"PointSize": 16, "Leading": 21}),
    ], name="Spécimen titres"))
    txt.append(text(x, ty2 + 260, w, 210, [
        ("Chapeau", "Aa", {"PointSize": 80, "Leading": 90}),
        ("Legende", "Nunito — textes"),
        ("Texte", "Lisible et douce, du Regular à l’ExtraBold.", {"PointSize": 16, "Leading": 21}),
    ], name="Spécimen textes"))
    return bg, ill, txt


def page_rendus():
    bg, ill, txt = [background()], [], []
    tx, ty, tw, th = cell(0, 0, 8, 1)
    txt.append(text(tx, ty - 6, tw, th + 20, [("Etiquette", "03 — MAQUETTE", {"FillColor": "Bleu"}),
                                              ("Titre", "LA MAQUETTE 3D")], name="Titre"))
    x, y, w, h = cell(0, 1, 8, 7)
    ill.append(image(x, y + 10, w, h - 10, "rendu_face.jpg", radius=36, name="Rendu — vue de face"))
    txt.append(caption(x + 26, y + h - 40, w - 52, "RENDU 3D — VUE DE FACE · VISUALISATION NON CONTRACTUELLE",
                       col="Blanc"))
    x, y, w, h = cell(8, 0, 4, 8)
    bg.append(stripes(x - 24, 0, W - x + 24, H))
    ill.append(image(x, y, w, cell(0, 0, 1, 5)[3], "rendu_complet.jpg", radius=32, name="Rendu — vue complète",
                     anchor=0.75))
    bx, by, bw, bh = cell(8, 5, 4, 3)
    ill.append(rect(bx, by, bw, bh, fill="Blanc", radius=28, name="Encadré rendu"))
    txt.append(text(bx + 28, by + 24, bw - 56, bh - 48, [
        ("Etiquette", "VERSION DÉFINITIVE", {"FillColor": "Rose"}),
        ("Texte", "Scène modélisée dans Blender à l’échelle 1:1, en mètres, avec trois caméras : face, face "
                  "complète, photo trottoir.", {"SpaceBefore": 8, "PointSize": 17, "Leading": 24}),
        ("Texte gras", "Fond retenu : violet lilas #DDD5F3. Les variantes de couleur des essais ne sont pas "
                       "retenues.", {"SpaceBefore": 8, "PointSize": 17, "Leading": 24}),
    ], name="Texte rendu"))
    return bg, ill, txt


def page_plans():
    bg, ill, txt = [background()], [], []
    tx, ty, tw, th = cell(0, 0, 8, 1)
    txt.append(text(tx, ty - 6, tw, th + 20, [("Etiquette", "03 — MAQUETTE · PLANS", {"FillColor": "Bleu"}),
                                              ("Titre", "PLAN D’IMPLANTATION")], name="Titre"))
    x, y, w, h = cell(0, 1, 8, 7)
    ill.append(rect(x, y + 10, w, h - 10, fill="Blanc", radius=28, name="Fond plan"))
    ill.append(image(x + 20, y + 30, w - 40, h - 80, "plan_dessus.jpg", fit="fit", name="Plan de dessus 1:10"))
    txt.append(caption(x + 26, y + h - 38, w - 52, "PLAN DE DESSUS · ÉCHELLE 1:10 SUR A3 · COTES EN MÈTRES"))
    x, y, w, h = cell(8, 0, 4, 8)
    bg.append(rect(x - 24, 0, W - x + 24, H, fill="Lilas", name="Panneau repères"))
    txt.append(text(x, y, w, 40, [("Etiquette", "REPÈRES")], name="Titre repères"))
    txt.append(lines_frame(x, y + 34, w, 150, [
        "x = 0 au centre de la façade, + vers la droite vu de la rue.",
        "y = 0 sur la face intérieure de la vitre avant, + vers le fond.",
        "z = hauteur depuis le plancher. Position = milieu de la découpe, au pied."], "Repères", size=16, lead=22,
        space=4))
    txt.append(text(x, y + 196, w, 40, [("Etiquette", "POSITIONS (X ; Y EN M)")], name="Titre positions"))
    pos = [("TAB", "Table 3D Ø 1,70 · h 0,75", "0 ; 1,10"), ("S01", "Tapis 2,40 × 1,70", "0 ; 1,10"),
           ("P01", "Poisson", "−1,27 ; 1,10"), ("P02", "Girafe", "−0,40 ; 2,04"), ("P03", "Flamant", "+0,42 ; 2,08"),
           ("P04", "Crocodile", "+1,15 ; 1,05"), ("P05", "Tigrou (sous la table)", "−0,05 ; 0,95"),
           ("M01", "Buffet", "+1,00 ; 2,30"), ("M02", "Lampe (sur le buffet, z 0,86)", "+1,38 ; 2,27"),
           ("M03", "Plante (contre la vitre droite)", "+1,52 ; 0,45")]
    yy = y + 232
    txt.append(lines_frame(x, yy, 60, 360, [p[0] for p in pos], "Positions — ID", size=15, lead=27, col="Rose"))
    txt.append(lines_frame(x + 62, yy, w - 170, 360, [p[1] for p in pos], "Positions — éléments", size=15, lead=27))
    txt.append(text(x + w - 112, yy, 112, 360, [("Texte gras", p[2], {"PointSize": 15, "Leading": 27,
                                                                        "Justification": "RightAlign"})
                                                 for p in pos], name="Positions — x ; y"))
    px, py, pw, ph = cell(8, 6, 4, 2)
    ill.append(image(px, py, pw, ph, "plan_table.jpg", fit="fit", fill="Blanc", radius=20,
                     name="Détail du dessus de table 1:5"))
    txt.append(caption(px, py - 26, pw, "DÉTAIL DE LA TABLE — OBJETS T01 → T10"))
    return bg, ill, txt


def page_elevations():
    bg, ill, txt = [background()], [], []
    x, y, w, h = cell(0, 0, 3, 8)
    bg.append(rect(0, 0, x + w + 30, H, fill="Lilas", name="Panneau fond"))
    ill.append(image(x, y, w, h, "elevation_fond.jpg", fit="fit", fill="Blanc", radius=20,
                     name="Élévation du fond imprimé 1:25"))
    tx, ty, tw, th = cell(4, 0, 8, 1)
    txt.append(text(tx, ty - 6, tw, th + 20, [("Etiquette", "03 — MAQUETTE · ÉLÉVATIONS", {"FillColor": "Bleu"}),
                                              ("Titre", "LE FOND ET LA SCÈNE")], name="Titre"))
    tx, ty, tw, th = cell(4, 1, 4, 2)
    txt.append(text(tx, ty + 14, tw, th, [
        ("Texte gras", "Fond imprimé F00 — 3,40 × 7,22 m", {"FillColor": "Prune"}),
        ("Texte", "Violet lilas #DDD5F3, rayures verticales #E7E0F8 de 9 cm au pas de 20 cm, depuis le bord "
                  "gauche. Fond perdu de 5 cm sur chaque côté.", {"PointSize": 17, "Leading": 24}),
    ], name="Texte fond"))
    fel = [("F01", "Cheminée", "1,20 × 1,09", "0,25", "0,00"), ("F02", "Horloge", "0,70 × 0,71", "1,40", "5,55"),
           ("F03", "Plante suspendue gauche", "0,59 × 1,25", "0,15", "5,20"),
           ("F04", "Plante suspendue droite", "0,79 × 1,15", "2,58", "5,30"),
           ("F05", "Tableau doré (girafes)", "0,85 × 0,64", "0,82", "2,35"),
           ("F06", "Cadre ovale lapin", "0,42 × 0,70", "0,29", "3,85"),
           ("F07", "Cadre violet singe", "0,62 × 0,39", "2,19", "4,85"),
           ("F08", "Cadre orange renard", "0,44 × 0,59", "2,70", "2,30")]
    tx, ty, tw, th = cell(4, 3, 4, 5)
    ill.append(rect(tx, ty, tw, th, fill="Blanc", radius=24, name="Encadré éléments du fond"))
    hdr = ["ID", "ÉLÉMENT", "L × H (M)", "X", "BAS"]
    cols = [(tx + 22, 50), (tx + 72, 230), (tx + 300, 110), (tx + 410, 60), (tx + 470, 60)]
    for (cx, cw), hd, k in zip(cols, hdr, range(5)):
        txt.append(text(cx, ty + 20, cw, 22, [("Etiquette", hd, {"PointSize": 11})], name=f"En-tête {hd}"))
        vals = [r[k] for r in fel]
        if k == 0:
            txt.append(lines_frame(cx, ty + 52, cw, th - 70, vals, "Fond — ID", size=15, lead=30, col="Rose"))
        else:
            txt.append(lines_frame(cx, ty + 52, cw, th - 70, vals, f"Fond — {hd.lower()}", size=15, lead=30))
    x2, y2, w2, h2 = cell(8, 1, 4, 5)
    ill.append(image(x2, y2 + 14, w2, h2 - 14, "elevation_face.jpg", fit="fit", fill="Blanc", radius=20,
                     name="Élévation de face 1:20"))
    txt.append(text(x2, cell(8, 6)[1] + 10, w2, 180, [
        ("Etiquette", "ÉLÉVATION DE FACE — MONTAGE", {"FillColor": "Prune"}),
        ("Texte", "Vue depuis la rue, sans perspective, à l’échelle 1:20. Plateau de table à 0,75 m ; "
                  "les découpes sont dessinées du fond vers l’avant.", {"PointSize": 16, "Leading": 22,
                                                                         "SpaceBefore": 6})],
                    name="Texte élévation face"))
    return bg, ill, txt


NOMENCLATURE = [
    ("P01", "Personnage — poisson", "60,9 × 187,9", "−1,27 ; 1,10 ; 0", "90 × 25"),
    ("P02", "Personnage — girafe", "101,8 × 187,9", "−0,40 ; 2,04 ; 0", "90 × 25"),
    ("P03", "Personnage — flamant", "83,1 × 182,9", "+0,42 ; 2,08 ; 0", "90 × 25"),
    ("P04", "Personnage — crocodile", "86,1 × 180,9", "+1,15 ; 1,05 ; 0", "90 × 25"),
    ("P05", "Personnage — tigrou (enfant)", "58,3 × 64,9", "−0,05 ; 0,95 ; 0", "36 × 25"),
    ("M01", "Mobilier — buffet", "132,9 × 92,3", "+1,00 ; 2,30 ; 0", "51 × 25"),
    ("M02", "Mobilier — lampe", "38,2 × 52,9", "+1,38 ; 2,27 ; 0,86", "cale / pied"),
    ("M03", "Mobilier — plante verte", "33,9 × 73,0", "+1,52 ; 0,45 ; 0", "40 × 25"),
    ("T01", "Table — chandelier", "26,7 × 57,9", "0,00 ; 1,60 ; 0,75", "cale / pied"),
    ("T02", "Table — saladier de fruits", "45,0 × 26,9", "−0,40 ; 1,35 ; 0,75", "cale / pied"),
    ("T03", "Table — pile de crêpes", "47,9 × 23,3", "−0,15 ; 1,05 ; 0,75", "cale / pied"),
    ("T04", "Table — galette", "39,0 × 33,2", "+0,32 ; 1,05 ; 0,75", "cale / pied"),
    ("T05", "Table — pot de confiture", "21,0 × 24,9", "−0,62 ; 1,00 ; 0,75", "cale / pied"),
    ("T06", "Table — verre 1", "18,6 × 21,6", "−0,40 ; 0,55 ; 0,75", "cale / pied"),
    ("T07", "Table — verre 2", "21,9 × 19,1", "+0,62 ; 1,15 ; 0,75", "cale / pied"),
    ("T08", "Table — verre 3", "16,5 × 26,0", "+0,05 ; 0,50 ; 0,75", "cale / pied"),
    ("T09", "Table — verre 4", "15,0 × 23,3", "+0,30 ; 1,50 ; 0,75", "cale / pied"),
    ("T10", "Table — verre 5", "16,6 × 22,2", "+0,45 ; 0,55 ; 0,75", "cale / pied"),
]


def page_nomenclature():
    bg, ill, txt = [background()], [], []
    tx, ty, tw, th = cell(0, 0, 9, 1)
    txt.append(text(tx, ty - 6, tw, th + 20, [("Etiquette", "04 — FABRICATION", {"FillColor": "Vert"}),
                                              ("Titre", "18 DÉCOUPES À FABRIQUER", {"PointSize": 58, "Leading": 66})],
                    name="Titre"))
    x, y, w, h = cell(0, 1, 8, 7)
    ill.append(rect(x, y + 6, w, h - 6, fill="Blanc", radius=24, name="Encadré nomenclature"))
    hdr = ["ID", "DÉSIGNATION", "DÉCOUPE L × H (CM)", "POSITION X ; Y ; Z (M)", "BÉQUILLE H × P (CM)"]
    cols = [(x + 24, 60), (x + 86, 380), (x + 470, 220), (x + 700, 240), (x + 950, w - 970)]
    lead = 37
    for i in range(0, len(NOMENCLATURE), 2):
        ill.append(rect(x + 12, y + 62 + i * lead + lead, w - 24, lead, fill="LilasClair", radius=6,
                        name="Ligne alternée"))
    for k, ((cx, cw), hd) in enumerate(zip(cols, hdr)):
        txt.append(text(cx, y + 26, cw, 24, [("Etiquette", hd, {"PointSize": 11})], name=f"En-tête {hd}"))
        vals = [r[k] for r in NOMENCLATURE]
        txt.append(lines_frame(cx, y + 62 + 7, cw, len(vals) * lead + 10, vals, f"Nomenclature — {hd.lower()}",
                               size=15, lead=lead, col="Rose" if k == 0 else None))
    x, y, w, h = cell(8, 0, 4, 8)
    bg.append(rect(x - 24, 0, W - x + 24, H, fill="Lilas", name="Panneau lots"))
    txt.append(text(x + 10, y, w - 10, 30, [("Etiquette", "4 LOTS DE FABRICATION")], name="Titre lots"))
    lots = [("A · Fond imprimé F00", "3 400 × 7 220 mm, papier peint intissé, bâche ou adhésif, M1 / B-s1,d0."),
            ("B · Tapis S01", "2 400 × 1 700 mm, vinyle de sol antidérapant (M1 / Cfl-s1)."),
            ("C · 18 découpes 2D", "Re-board 16 mm ou PVC expansé 5 mm M1, impression UV, découpe numérique."),
            ("D · Table 3D TAB", "Ø 1,70 m, h 0,75 m, jaune #FFD23F, trait noir 7 mm, vernis mat.")]
    paras = []
    for i, (t, d) in enumerate(lots):
        paras.append(("Legende", t, {"SpaceBefore": 0 if i == 0 else 10, "FillColor": "Prune"}))
        paras.append(("Texte", d, {"PointSize": 15, "Leading": 20}))
    txt.append(text(x + 10, y + 36, w - 10, 300, paras, name="Lots"))
    txt.append(text(x + 10, y + 340, w - 10, 200, [
        ("Etiquette", "POUR L’IMPRIMEUR", {"FillColor": "Rose"}),
        ("Texte", "Fichiers en RVB, conversion CMJN FOGRA39/51 par l’imprimeur. BAT couleur obligatoire pour "
                  "le violet et les personnages. Découpes en PDF vectoriel 1:1, trait de coupe magenta "
                  "« CutContour » 0,25 pt, marge blanche de 1,5 cm incluse.",
         {"PointSize": 15, "Leading": 21, "SpaceBefore": 6})], name="Consignes imprimeur"))
    bx, by, bw, bh = cell(8, 5, 4, 3)
    ill.append(rect(bx + 10, by - 10, bw - 10, bh + 10, fill="Blanc", radius=24, name="Encadré mobilier"))
    ill.append(image(bx + 30, by + 10, bw * 0.58, bh - 70, "M01_buffet.jpg", fit="fit", name="M01 buffet 1:1"))
    ill.append(image(bx + 40 + bw * 0.58, by + 10, bw * 0.32, bh - 70, "M02_lampe.jpg", fit="fit",
                     name="M02 lampe 1:1"))
    txt.append(caption(bx + 30, by + bh - 50, bw - 50, "M01 BUFFET · M02 LAMPE — FICHIERS 1:1 AVEC CUTCONTOUR"))
    return bg, ill, txt


def page_montage():
    bg, ill, txt = [background()], [], []
    tx, ty, tw, th = cell(0, 0, 7, 1)
    txt.append(text(tx, ty - 6, tw, th + 20, [("Etiquette", "04 — FABRICATION", {"FillColor": "Vert"}),
                                              ("Titre", "ORDRE DE MONTAGE")], name="Titre"))
    steps = ["Pose du fond imprimé F00 sur toute la hauteur.",
             "Pose du tapis S01, centré sur (0 ; 1,10).",
             "Mise en place de la table 3D, centre (0 ; 1,10).",
             "Découpes du fond : M01 buffet + M02 lampe, P02 girafe, P03 flamant.",
             "Objets de table T01 → T10, du fond vers l’avant.",
             "P05 tigrou sous la table (hauteur libre ≥ 0,63 m).",
             "Découpes avant : P01 poisson, P04 crocodile, M03 plante contre la vitre droite.",
             "Contrôle visuel depuis le trottoir et photo de face."]
    cols_ = ["Rose", "Jaune", "Bleu", "Vert", "Rose", "Jaune", "Bleu", "Vert"]
    for i, s in enumerate(steps):
        col = i // 4
        row = i % 4
        sx = cell(col * 4, 0)[0]
        sy = cell(0, 1)[1] + 20 + row * 200
        ill.append(oval(sx + 44, sy + 44, 44, fill=cols_[i], name=f"Étape {i+1}"))
        txt.append(text(sx, sy + 14, 88, 60, [("Numero", str(i + 1), {"PointSize": 36, "Leading": 40,
                                                                       "FillColor": "Prune"})],
                        name=f"Numéro étape {i+1}", valign="CenterAlign"))
        txt.append(text(sx + 110, sy + 26, 3 * (COLW + GUT) + COLW - 130, 150,
                        [("Texte", s, {"PointSize": 22, "Leading": 30})], name=f"Texte étape {i+1}"))
    x, y, w, h = cell(8, 0, 4, 8)
    bg.append(stripes(x - 24, 0, W - x + 24, H))
    ill.append(rect(x, y, w, h, fill="Blanc", radius=28, name="Encadré à vérifier"))
    checks = ["Cotes réelles de la vitrine (télémètre ou plans Promenade / Redevco) : les cotes viennent "
              "d’une mesure sur photo.",
              "Hauteur réelle du logo PS et sa position (vitre avant ou fond).",
              "Normes incendie ERP (M1 / B-s1,d0) pour tous les supports.",
              "Tailles des personnages : adultes 1,78 à 1,85 m, enfant accroupi 0,62 m.",
              "Test à l’échelle 1 : imprimer un personnage sur papier et le placer en vitrine.",
              "Fond perdu et raccord des lés avec l’imprimeur ; BAT couleur pour le violet."]
    paras = [("Etiquette", "À VÉRIFIER AVANT DE COMMANDER", {"FillColor": "Rose"})]
    for i, c in enumerate(checks):
        paras.append(("Texte", f"□  {c}", {"PointSize": 18, "Leading": 25, "SpaceBefore": 14 if i == 0 else 12}))
    paras.append(("Etiquette", "TABLE 3D — LOT D", {"FillColor": "Rose", "SpaceBefore": 34}))
    paras.append(("Texte", "Ø 1,70 m, h 0,75 m, 4 pieds, centre (0 ; 1,10). Jaune #FFD23F, trait noir ≈ 7 mm "
                           "sur les chants haut et bas du plateau, anneau noir au pied, vernis mat. Hauteur libre "
                           "sous plateau ≥ 0,63 m.", {"PointSize": 18, "Leading": 25, "SpaceBefore": 10}))
    txt.append(text(x + 30, y + 28, w - 60, h - 56, paras, name="Liste à vérifier"))
    return bg, ill, txt


PAGES = [("Couverture", page_cover), ("Sommaire", page_sommaire), ("Contexte", page_contexte),
         ("Concept", page_concept), ("Maquette", page_rendus), ("Plans", page_plans),
         ("Élévations", page_elevations), ("Nomenclature", page_nomenclature), ("Montage", page_montage)]


# ================================================================ IDML
class Ids:
    n = 0

    @classmethod
    def new(cls, p="uz"):
        cls.n += 1
        return f"{p}{cls.n:x}"


LAYERS = [("Grille modulaire", "grid"), ("Textes", "txt"), ("Illustrations", "ill"), ("Fond", "bg")]
LAYER_IDS = {k: f"uzL{k}" for _, k in LAYERS}


def fmt(v):
    return ("%.3f" % v).rstrip("0").rstrip(".")


def pt(p):
    return f"{fmt(p[0])} {fmt(p[1] - H / 2)}"


def geometry(pts, open_):
    rows = "".join(
        f'<PathPointType Anchor="{pt(a)}" LeftDirection="{pt(l)}" RightDirection="{pt(r)}"/>' for a, l, r in pts)
    return (f'<Properties><PathGeometry><GeometryPathType PathOpen="{"true" if open_ else "false"}">'
            f'<PathPointArray>{rows}</PathPointArray></GeometryPathType></PathGeometry></Properties>')


def col_ref(c):
    return f"Color/{c}" if c else "Swatch/None"


def image_fit(im):
    x, y, w, h = im["box"]
    iw, ih = im["iw"], im["ih"]
    sc = (max if im["fit"] == "fill" else min)(w / iw, h / ih)
    return sc, x + (w - iw * sc) / 2, y + (h - ih * sc) * im.get("anchor", 0.5)


def image_xml(im):
    sc, tx, ty = image_fit(im)
    iid, lid = Ids.new("uzi"), Ids.new("uzk")
    ppi = fmt(72 / sc)
    return (f'<Image Self="{iid}" Space="$ID/#Links_RGB" ActualPpi="72 72" EffectivePpi="{ppi} {ppi}" '
            f'ImageRenderingIntent="UseColorSettings" LocalDisplaySetting="Default" ImageTypeName="$ID/JPEG" '
            f'AppliedObjectStyle="ObjectStyle/$ID/[None]" Visible="true" Name="$ID/" '
            f'ItemTransform="{fmt(sc)} 0 0 {fmt(sc)} {fmt(tx)} {fmt(ty - H / 2)}">'
            f'<Properties><Profile type="string">$ID/Embedded</Profile>'
            f'<GraphicBounds Left="0" Top="0" Right="{im["iw"]}" Bottom="{im["ih"]}"/></Properties>'
            f'<Link Self="{lid}" AssetURL="$ID/" AssetID="$ID/" LinkResourceURI="file:Links/{im["file"]}" '
            f'LinkResourceFormat="$ID/JPEG" StoredState="Normal" LinkClassID="35906" LinkClientID="257" '
            f'LinkResourceModified="false" LinkObjectModified="false" ShowInUI="true" CanEmbed="true" '
            f'CanUnembed="true" CanPackage="true" ImportPolicy="NoAutoImport" ExportPolicy="NoAutoExport" '
            f'LinkImportStopped="false"/></Image>')


def idml_item(it, layer, stories):
    sid = Ids.new()
    if it["type"] == "group":
        inner = "".join(idml_item(c, layer, stories) for c in it["items"])
        return (f'<Group Self="{sid}" ItemLayer="{layer}" Locked="false" Visible="true" Name="{escape(it["name"])}" '
                f'AppliedObjectStyle="ObjectStyle/$ID/[None]" ItemTransform="1 0 0 1 0 0">{inner}</Group>')
    if it["type"] == "text":
        story = Ids.new("uzs")
        stories.append((story, it))
        x, y, w, h = it["x"], it["y"], it["w"], it["h"]
        return (f'<TextFrame Self="{sid}" ParentStory="{story}" PreviousTextFrame="n" NextTextFrame="n" '
                f'ContentType="TextType" ItemLayer="{layer}" Locked="false" Visible="true" '
                f'Name="{escape(it["name"])}" AppliedObjectStyle="ObjectStyle/$ID/[Normal Text Frame]" '
                f'FillColor="Swatch/None" StrokeColor="Swatch/None" StrokeWeight="0" ItemTransform="1 0 0 1 0 0">'
                f'{geometry(rect_pts(x, y, w, h), False)}'
                f'<TextFramePreference TextColumnCount="1" AutoSizingType="Off" '
                f'VerticalJustification="{it["valign"]}" FirstBaselineOffset="AscentOffset" '
                f'InsetSpacing="0 0 0 0"/></TextFrame>')
    kind = it["kind"]
    attrs = (f'Self="{sid}" ItemLayer="{layer}" Locked="false" Visible="true" Name="{escape(it["name"])}" '
             f'AppliedObjectStyle="ObjectStyle/$ID/[None]" ContentType="{"GraphicType" if it.get("graphic") else "Unassigned"}" '
             f'FillColor="{col_ref(it["fill"])}" StrokeColor="{col_ref(it["stroke"])}" '
             f'StrokeWeight="{fmt(it["sw"] if it["stroke"] else 0)}" ItemTransform="1 0 0 1 0 0"')
    if it["cap"]:
        attrs += ' EndCap="RoundEndCap" EndJoin="RoundEndJoin"'
    if it["radius"]:
        r = fmt(it["radius"])
        for c in ("TopLeft", "TopRight", "BottomLeft", "BottomRight"):
            attrs += f' {c}CornerOption="RoundedCorner" {c}CornerRadius="{r}"'
    extra = '<FrameFittingOption FittingOnEmptyFrame="FillProportionally"/>' if it.get("graphic") else ""
    if it.get("image"):
        extra += image_xml(it["image"])
    return f'<{kind} {attrs}>{geometry(it["pts"], it["open"])}{extra}</{kind}>'


CHAR_ATTRS = {"FillColor", "PointSize", "FontStyle", "Tracking"}
PARA_ATTRS = {"Justification", "SpaceBefore", "SpaceAfter"}


def char_range(content, ov, last):
    attrs = ""
    props = ""
    for k, v in ov.items():
        if k == "FillColor":
            attrs += f' FillColor="Color/{v}"'
        elif k in ("PointSize", "Tracking", "FontStyle"):
            attrs += f' {k}="{v}"'
        elif k == "Leading":
            props += f'<Leading type="unit">{v}</Leading>'
    props = f"<Properties>{props}</Properties>" if props else ""
    br = "" if last else "<Br/>"
    return (f'<CharacterStyleRange AppliedCharacterStyle="CharacterStyle/$ID/[No character style]"{attrs}>'
            f'{props}<Content>{escape(content)}</Content>{br}</CharacterStyleRange>')


def story_xml(sid, it):
    body = ""
    paras = it["paras"]
    runs_all = it.get("runs")
    for i, (style, content, ov) in enumerate(paras):
        pattrs = "".join(f' {k}="{v}"' for k, v in ov.items() if k in PARA_ATTRS)
        cov = {k: v for k, v in ov.items() if k not in PARA_ATTRS}
        last = i == len(paras) - 1
        if runs_all:
            runs = runs_all[i]
            inner = "".join(char_range(c, {**cov, **o}, True if j < len(runs) - 1 else last)
                            for j, (c, o) in enumerate(runs))
        else:
            inner = char_range(content, cov, last)
        body += (f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{escape(style)}"{pattrs}>'
                 f'{inner}</ParagraphStyleRange>')
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<idPkg:Story xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="10.0">'
            f'<Story Self="{sid}" AppliedTOCStyle="n" TrackChanges="false" StoryTitle="$ID/" AppliedNamedGrid="n">'
            f'<StoryPreference OpticalMarginAlignment="false" OpticalMarginSize="12" FrameType="TextFrameType" '
            f'StoryOrientation="Horizontal" StoryDirection="LeftToRightDirection"/>{body}</Story></idPkg:Story>')


def columns_positions():
    pos = []
    for c in range(COLS):
        s = c * (COLW + GUT)
        pos += [fmt(s), fmt(s + COLW)]
    return " ".join(pos)


def page_xml(self_id, name, master, section):
    applied = f'AppliedMaster="{master}"' if master != "n" else 'AppliedMaster="n"'
    return (f'<Page Self="{self_id}" AppliedAlternateLayout="{section}" LayoutRule="Off" '
            f'SnapshotBlendingMode="IgnoreLayoutSnapshots" OptionalPage="false" GeometricBounds="0 0 {H} {W}" '
            f'ItemTransform="1 0 0 1 0 {fmt(-H / 2)}" Name="{name}" '
            f'AppliedTrapPreset="TrapPreset/$ID/kDefaultTrapStyleName" OverrideList="" {applied} '
            f'MasterPageTransform="1 0 0 1 0 0" TabOrder="" GridStartingPoint="TopOutside" UseMasterGrid="true">'
            f'<Properties><PageColor type="enumeration">UseMasterColor</PageColor></Properties>'
            f'<MarginPreference ColumnCount="{COLS}" ColumnGutter="{GUT}" Top="{MARGIN}" Bottom="{MARGIN}" '
            f'Left="{MARGIN}" Right="{MARGIN}" ColumnDirection="Horizontal" ColumnsPositions="{columns_positions()}"/>'
            f'</Page>')


def build_idml(out_path):
    tpl = os.path.join(HERE, "template")
    work = os.path.join(HERE, "idml")
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree(tpl, work)
    for d in ("Spreads", "Stories", "MasterSpreads"):
        os.makedirs(os.path.join(work, d))
    PKG = 'xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="10.0"'
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    section = "uzSection"
    master = "uzMaster"
    # gabarit
    with open(os.path.join(work, "MasterSpreads", f"MasterSpread_{master}.xml"), "w", encoding="utf-8") as f:
        f.write(head + f'<idPkg:MasterSpread {PKG}><MasterSpread Self="{master}" ItemTransform="1 0 0 1 0 0" '
                f'OverriddenPageItemProps="" Name="A-Gabarit" NamePrefix="A" BaseName="Gabarit" ShowMasterItems="true" '
                f'PageCount="1" PrimaryTextFrame="n"><Properties><PageColor type="enumeration">UseMasterColor'
                f'</PageColor></Properties>{page_xml("uzMasterPage", "A", "n", "n")}</MasterSpread>'
                f'</idPkg:MasterSpread>')
    spreads, stories, first_page = [], [], None
    for i, (label, fn) in enumerate(PAGES):
        bg, ill, txt = fn()
        if i > 0:
            txt += folio(i + 1, label)
        sp, pg = f"uzSpread{i+1}", f"uzPage{i+1}"
        first_page = first_page or pg
        items = ""
        for layer_key, lst in (("bg", bg), ("ill", ill), ("txt", txt), ("grid", grid_layer())):
            for it in lst:
                items += idml_item(it, LAYER_IDS[layer_key], stories)
        with open(os.path.join(work, "Spreads", f"Spread_{sp}.xml"), "w", encoding="utf-8") as f:
            f.write(head + f'<idPkg:Spread {PKG}><Spread Self="{sp}" FlattenerOverride="Default" '
                    f'AllowPageShuffle="true" ItemTransform="1 0 0 1 0 0" ShowMasterItems="true" PageCount="1" '
                    f'BindingLocation="0" PageTransitionType="None" PageTransitionDirection="NotApplicable" '
                    f'PageTransitionDuration="Medium">{page_xml(pg, str(i + 1), master, section)}{items}'
                    f'</Spread></idPkg:Spread>')
        spreads.append(sp)
    for sid, it in stories:
        with open(os.path.join(work, "Stories", f"Story_{sid}.xml"), "w", encoding="utf-8") as f:
            f.write(story_xml(sid, it))

    # --- designmap
    dm_path = os.path.join(work, "designmap.xml")
    dm = open(dm_path, encoding="utf-8").read()
    story_ids = [s for s, _ in stories]
    dm = re.sub(r'StoryList="[^"]*"', f'StoryList="{" ".join(story_ids + ["uzBacking"])}"', dm, count=1)
    dm = re.sub(r'ActiveLayer="[^"]*"', f'ActiveLayer="{LAYER_IDS["txt"]}"', dm, count=1)
    dm = re.sub(r'\s*<idPkg:Story src="[^"]*" />', "", dm)
    dm = re.sub(r'\s*<idPkg:Mapping src="[^"]*" />', "", dm)
    layers = ""
    for name, key in LAYERS:
        grid = key == "grid"
        layers += (f'<Layer Self="{LAYER_IDS[key]}" Name="{name}" Visible="true" Locked="{"true" if grid else "false"}" '
                   f'IgnoreWrap="false" ShowGuides="true" LockGuides="false" UI="true" Expendable="true" '
                   f'Printable="{"false" if grid else "true"}"><Properties><LayerColor type="enumeration">'
                   f'{"Cyan" if grid else "LightBlue"}</LayerColor></Properties></Layer>\n\t')
    dm = re.sub(r'<Layer Self=.*?</Layer>\s*', layers, dm, count=1, flags=re.S)
    dm = re.sub(r'<idPkg:MasterSpread src="[^"]*" />',
                f'<idPkg:MasterSpread src="MasterSpreads/MasterSpread_{master}.xml" />', dm)
    dm = re.sub(r'<idPkg:Spread src="[^"]*" />',
                "\n\t".join(f'<idPkg:Spread src="Spreads/Spread_{s}.xml" />' for s in spreads), dm)
    dm = re.sub(r'<Section Self=.*?</Section>',
                f'<Section Self="{section}" Length="{len(PAGES)}" AlternateLayoutLength="{len(PAGES)}" '
                f'AlternateLayout="Personnalisées H" Name="" ContinueNumbering="true" IncludeSectionPrefix="false" '
                f'Marker="" PageStart="uzPage1" SectionPrefix=""><Properties><PageNumberStyle type="enumeration">'
                f'Arabic</PageNumberStyle></Properties></Section>', dm, count=1, flags=re.S)
    dm = dm.replace('<idPkg:BackingStory src="XML/BackingStory.xml" />',
                    '<idPkg:BackingStory src="XML/BackingStory.xml" />\n\t' +
                    "\n\t".join(f'<idPkg:Story src="Stories/Story_{s}.xml" />' for s in story_ids))
    swatches = "".join(f'<ColorGroupSwatch Self="uzCGS{c}" SwatchItemRef="Color/{c}" />' for c in COLORS)
    dm = dm.replace("</ColorGroup>", swatches + "</ColorGroup>", 1)
    open(dm_path, "w", encoding="utf-8").write(dm)

    # --- BackingStory / Tags (sans structure XML)
    open(os.path.join(work, "XML", "BackingStory.xml"), "w", encoding="utf-8").write(
        head + f'<idPkg:BackingStory {PKG}><XmlStory Self="uzBacking" AppliedTOCStyle="n" TrackChanges="false" '
        f'StoryTitle="$ID/" AppliedNamedGrid="n"><ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/$ID/'
        f'NormalParagraphStyle"><CharacterStyleRange AppliedCharacterStyle="CharacterStyle/$ID/[No character style]">'
        f'<Content>﻿</Content><XMLElement Self="uzRoot" MarkupTag="XMLTag/Root"/></CharacterStyleRange>'
        f'</ParagraphStyleRange></XmlStory></idPkg:BackingStory>')
    open(os.path.join(work, "XML", "Tags.xml"), "w", encoding="utf-8").write(
        head + f'<idPkg:Tags {PKG}><XMLTag Self="XMLTag/Root" Name="Root"><Properties><TagColor type="enumeration">'
        f'LightBlue</TagColor></Properties></XMLTag></idPkg:Tags>')

    # --- couleurs
    gp = os.path.join(work, "Resources", "Graphic.xml")
    g = open(gp, encoding="utf-8").read()
    cols = "".join(
        f'<Color Self="Color/{n}" Model="Process" Space="RGB" ColorValue="{r} {gg} {b}" ColorOverride="Normal" '
        f'AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="{n}" ColorEditable="true" '
        f'ColorRemovable="true" Visible="true" SwatchCreatorID="7937" />\n\t' for n, (r, gg, b) in COLORS.items())
    i = g.index("<Color ")
    g = g[:i] + cols + g[i:]
    open(gp, "w", encoding="utf-8").write(g)

    # --- polices (identifiants Adobe Fonts : InDesign peut les activer automatiquement)
    fp = os.path.join(work, "Resources", "Fonts.xml")
    f_ = open(fp, encoding="utf-8").read()
    fams = ""
    for fam, styles in FONTS.items():
        fid = "uzFam" + fam.replace(" ", "")
        fonts_ = ""
        for style, ps, tk in styles:
            full = f"{fam} {style}"
            fonts_ += (f'<Font Self="{fid}Fontn{escape(full)}" FontFamily="{fam}" Name="{escape(full)}" '
                       f'PostScriptName="{ps}" Status="NotAvailable" FontStyleName="{style}" FontType="OpenTypeTT" '
                       f'WritingScript="0" FullName="{escape(full)}" FullNameNative="{escape(full)}" '
                       f'FontStyleNameNative="{style}" PlatformName="$ID/" Version="$ID/" TypekitID="{tk}" />')
        fams += f'<FontFamily Self="{fid}" Name="{fam}">{fonts_}</FontFamily>\n\t'
    i = f_.index("<FontFamily ")
    f_ = f_[:i] + fams + f_[i:]
    open(fp, "w", encoding="utf-8").write(f_)

    # --- styles de paragraphe
    sp_ = os.path.join(work, "Resources", "Styles.xml")
    s = open(sp_, encoding="utf-8").read()
    ps = ""
    for name, (font, style, size, lead, track, col, just) in PSTYLES.items():
        ps += (f'<ParagraphStyle Self="ParagraphStyle/{escape(name)}" Name="{escape(name)}" Imported="false" '
               f'NextStyle="ParagraphStyle/{escape(name)}" KeyboardShortcut="0 0" FontStyle="{style}" '
               f'PointSize="{size}" Tracking="{track}" FillColor="Color/{col}" Justification="{just}" '
               f'Hyphenation="false" AppliedLanguage="$ID/French" SpaceBefore="0" SpaceAfter="0">'
               f'<Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn>'
               f'<PreviewColor type="enumeration">Nothing</PreviewColor>'
               f'<AppliedFont type="string">{font}</AppliedFont><Leading type="unit">{lead}</Leading>'
               f'</Properties></ParagraphStyle>\n\t\t')
    s = s.replace("</RootParagraphStyleGroup>", ps + "</RootParagraphStyleGroup>", 1)
    open(sp_, "w", encoding="utf-8").write(s)

    # --- préférences document
    pp = os.path.join(work, "Resources", "Preferences.xml")
    p = open(pp, encoding="utf-8").read()
    p = re.sub(r'(<DocumentPreference [^>]*?)PageHeight="[^"]*"', rf'\1PageHeight="{H}"', p)
    p = re.sub(r'(<DocumentPreference [^>]*?)PageWidth="[^"]*"', rf'\1PageWidth="{W}"', p)
    p = re.sub(r'(<DocumentPreference [^>]*?)PagesPerDocument="[^"]*"', rf'\1PagesPerDocument="{len(PAGES)}"', p)
    p = re.sub(r'(<DocumentPreference [^>]*?)FacingPages="[^"]*"', r'\1FacingPages="false"', p)
    p = re.sub(r'(<DocumentPreference [^>]*?)Intent="[^"]*"', r'\1Intent="WebIntent"', p)
    for k in ("HorizontalMeasurementUnits", "VerticalMeasurementUnits"):
        p = re.sub(rf'(<ViewPreference [^>]*?){k}="[^"]*"', rf'\1{k}="Pixels"', p)
    open(pp, "w", encoding="utf-8").write(p)

    # --- zip (mimetype en premier, non compressé)
    if os.path.exists(out_path):
        os.remove(out_path)
    with zipfile.ZipFile(out_path, "w") as z:
        z.write(os.path.join(work, "mimetype"), "mimetype", compress_type=zipfile.ZIP_STORED)
        for root, _, files in os.walk(work):
            for fn in sorted(files):
                full = os.path.join(root, fn)
                arc = os.path.relpath(full, work).replace(os.sep, "/")
                if arc != "mimetype":
                    z.write(full, arc, compress_type=zipfile.ZIP_DEFLATED)
    return work


# ================================================================ aperçu SVG
def rgb(c):
    return "none" if not c else "rgb(%d,%d,%d)" % COLORS[c]


def svg_d(pts, open_):
    d = f"M{fmt(pts[0][0][0])},{fmt(pts[0][0][1])}"
    seq = list(range(1, len(pts))) + ([0] if not open_ else [])
    prev = 0
    for i in seq:
        d += (f" C{fmt(pts[prev][2][0])},{fmt(pts[prev][2][1])} {fmt(pts[i][1][0])},{fmt(pts[i][1][1])} "
              f"{fmt(pts[i][0][0])},{fmt(pts[i][0][1])}")
        prev = i
    return d + ("" if open_ else " Z")


def svg_item(it):
    if it["type"] == "group":
        return "<g>" + "".join(svg_item(c) for c in it["items"]) + "</g>"
    if it["type"] == "text":
        html = ""
        paras = it["paras"]
        for i, (style, content, ov) in enumerate(paras):
            font, fs, size, lead, track, col, just = PSTYLES[style]
            size = ov.get("PointSize", size)
            lead = ov.get("Leading", lead if "PointSize" not in ov else lead * size / PSTYLES[style][2])
            col = ov.get("FillColor", col)
            just = {"LeftAlign": "left", "CenterAlign": "center", "RightAlign": "right"}[ov.get("Justification", just)]
            fs = ov.get("FontStyle", fs)
            track = ov.get("Tracking", track)
            runs = it["runs"][i] if it.get("runs") else [(content, {})]
            spans = ""
            for c, o in runs:
                st = ""
                if "FillColor" in o:
                    st += f"color:{rgb(o['FillColor'])};"
                if "FontStyle" in o:
                    st += f"font-weight:{CSS_WEIGHT[o['FontStyle']]};"
                spans += f'<span style="{st}">{escape(c).replace(chr(0x2028), "<br/>")}</span>'
            html += (f'<div style="font-family:\'{font}\';font-weight:{CSS_WEIGHT[fs]};font-size:{size}px;'
                     f'line-height:{lead}px;letter-spacing:{track / 1000}em;color:{rgb(col)};text-align:{just};'
                     f'margin-top:{ov.get("SpaceBefore", 0)}px">{spans or "&#8203;"}</div>')
        va = {"TopAlign": "flex-start", "CenterAlign": "center", "BottomAlign": "flex-end"}[it["valign"]]
        return (f'<foreignObject x="{fmt(it["x"])}" y="{fmt(it["y"])}" width="{fmt(it["w"])}" height="{fmt(it["h"])}">'
                f'<div xmlns="http://www.w3.org/1999/xhtml" style="width:100%;height:100%;display:flex;'
                f'flex-direction:column;justify-content:{va}">{html}</div></foreignObject>')
    if it.get("image"):
        im = it["image"]
        sc, tx, ty = image_fit(im)
        cid = Ids.new("clip")
        if it["kind"] == "Rectangle":
            (x0, y0), (_, y1), (x1, _) = it["pts"][0][0], it["pts"][1][0], it["pts"][2][0]
            clip = f'<rect x="{fmt(x0)}" y="{fmt(y0)}" width="{fmt(x1 - x0)}" height="{fmt(y1 - y0)}" rx="{fmt(it["radius"])}"/>'
        else:
            clip = f'<path d="{svg_d(it["pts"], False)}"/>'
        bgfill = (clip.replace("/>", f' fill="{rgb(it["fill"])}"/>')) if it["fill"] else ""
        return (f'<clipPath id="{cid}">{clip}</clipPath>{bgfill}<image href="../../Links/{im["file"]}" '
                f'x="{fmt(tx)}" y="{fmt(ty)}" width="{fmt(im["iw"] * sc)}" height="{fmt(im["ih"] * sc)}" '
                f'clip-path="url(#{cid})" preserveAspectRatio="none"/>')
    if it["kind"] == "Rectangle":
        (x0, y0), (_, y1), (x1, _) = it["pts"][0][0], it["pts"][1][0], it["pts"][2][0]
        out = (f'<rect x="{fmt(x0)}" y="{fmt(y0)}" width="{fmt(x1 - x0)}" height="{fmt(y1 - y0)}" '
               f'rx="{fmt(it["radius"])}" fill="{rgb(it["fill"])}" stroke="{rgb(it["stroke"])}" '
               f'stroke-width="{it["sw"]}"/>')
        if it.get("graphic"):
            r = it["radius"] * 0.3
            out += (f'<path d="M{fmt(x0 + r)},{fmt(y0 + r)} L{fmt(x1 - r)},{fmt(y1 - r)} M{fmt(x1 - r)},{fmt(y0 + r)} '
                    f'L{fmt(x0 + r)},{fmt(y1 - r)}" stroke="rgba(24,76,92,.25)" stroke-width="2"/>')
        return out
    cap = ' stroke-linecap="round" stroke-linejoin="round"' if it["cap"] else ""
    return (f'<path d="{svg_d(it["pts"], it["open"])}" fill="{rgb(it["fill"])}" stroke="{rgb(it["stroke"])}" '
            f'stroke-width="{it["sw"]}"{cap}/>')


def build_preview(out_dir, with_grid):
    os.makedirs(out_dir, exist_ok=True)
    pages = []
    for i, (label, fn) in enumerate(PAGES):
        bg, ill, txt = fn()
        if i > 0:
            txt += folio(i + 1, label)
        layers = bg + ill + txt + (grid_layer() if with_grid else [])
        body = "".join(svg_item(it) for it in layers)
        pages.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
                     f'{body}</svg>')
    fonts = ("@font-face{font-family:'Dela Gothic One';src:url('../../fonts/DelaGothicOne-Regular.ttf')}"
             "@font-face{font-family:'Nunito';font-weight:400;src:url('../../fonts/Nunito-Regular.ttf')}"
             "@font-face{font-family:'Nunito';font-weight:700;src:url('../../fonts/Nunito-Bold.ttf')}"
             "@font-face{font-family:'Nunito';font-weight:800;src:url('../../fonts/Nunito-ExtraBold.ttf')}")
    html = (f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Le Grand Goûter — aperçu</title><style>{fonts}'
            f'@page{{size:{W}px {H}px;margin:0}}body{{margin:0;background:#333}}'
            f'.p{{width:{W}px;height:{H}px;page-break-after:always;overflow:hidden}}'
            f'.p svg{{display:block}}</style></head><body>'
            + "".join(f'<div class="p">{p}</div>' for p in pages) + "</body></html>")
    name = "apercu_grille.html" if with_grid else "apercu.html"
    with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    out = os.path.join(HERE, "..", "Le_Grand_Gouter_vitrine.idml")
    build_idml(out)
    build_preview(os.path.join(HERE, "preview"), False)
    build_preview(os.path.join(HERE, "preview"), True)
    print("ok", os.path.abspath(out))
