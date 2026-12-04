"""Génère la présentation « Promenade Sainte-Catherine — scénographie de vitrine ».

Sorties :
  ../Promenade_Sainte-Catherine_vitrine.idml  (InDesign, entièrement éditable)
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
    "Creme": (248, 240, 224), "Teal": (24, 76, 92), "Orange": (255, 112, 30),
    "Rose": (244, 92, 160), "Ciel": (126, 202, 240), "Bleu": (44, 92, 214),
    "Jaune": (255, 204, 28), "Rouge": (232, 42, 48), "Vert": (44, 112, 66),
    "Lilas": (150, 112, 224), "Encre": (28, 28, 30), "Blanc": (255, 255, 255),
    "BleuPale": (206, 233, 245), "Pierre": (232, 218, 192), "PierreOmbre": (214, 196, 164),
    "Bois": (226, 192, 150), "Grille": (0, 170, 255),
}

# ---------------------------------------------------------------- styles de paragraphe
#  nom : (police, graisse, corps, interlignage, approche, couleur, alignement)
PSTYLES = {
    "Titre XL": ("Dela Gothic One", "Regular", 190, 190, 30, "Teal", "CenterAlign"),
    "Titre": ("Dela Gothic One", "Regular", 64, 74, 30, "Teal", "LeftAlign"),
    "Titre S": ("Dela Gothic One", "Regular", 30, 36, 20, "Teal", "LeftAlign"),
    "Numero": ("Dela Gothic One", "Regular", 56, 56, 0, "Blanc", "CenterAlign"),
    "Chiffre": ("Dela Gothic One", "Regular", 52, 56, 0, "Orange", "LeftAlign"),
    "Chapeau": ("Nunito", "ExtraBold", 28, 38, 0, "Teal", "LeftAlign"),
    "Texte": ("Nunito", "Regular", 21, 31, 0, "Encre", "LeftAlign"),
    "Texte gras": ("Nunito", "Bold", 21, 31, 0, "Encre", "LeftAlign"),
    "Legende": ("Nunito", "Bold", 17, 23, 0, "Teal", "LeftAlign"),
    "Etiquette": ("Nunito", "ExtraBold", 15, 18, 120, "Teal", "LeftAlign"),
    "Folio": ("Nunito", "ExtraBold", 14, 18, 150, "Teal", "LeftAlign"),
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
def background(col="Creme"):
    return rect(0, 0, W, H, fill=col, name="Fond de page")


def folio(num, label):
    x, y, w, h = cell(0, 7, 6, 1)
    x2, _, w2, _ = cell(9, 7, 3, 1)
    yy = H - 60
    return [
        text(x, yy, w, 24, [("Folio", "PROMENADE SAINTE-CATHERINE — SCÉNOGRAPHIE DE VITRINE")], name="Folio gauche"),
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


# ================================================================ PAGES
TITLE = "PROMENADE SAINTE-CATHERINE"


def photo(x, y, w, h, label, radius=32, fill="BleuPale", name="Bloc photo"):
    """Bloc image vide (cadre graphique InDesign) + légende à remplacer."""
    fr = rect(x, y, w, h, fill=fill, radius=radius, name=name)
    fr["graphic"] = True
    lab = text(x + 24, y + h / 2 - 30, w - 48, 60,
               [("Etiquette", "PHOTO", {"Justification": "CenterAlign", "FillColor": "Teal"}),
                ("Legende", label, {"Justification": "CenterAlign", "FontStyle": "Regular"})],
               name=f"Légende photo — {label}", valign="CenterAlign")
    return fr, lab


def page_cover():
    bg, ill, txt = [background()], [], []
    ill.append(line([(-40, 300), (90, 150), (60, 40), (190, -20), (300, 60), (250, 170), (380, 220)], "Rose", 46,
                    name="Ruban rose"))
    ill.append(line([(1980, 470), (1800, 430), (1700, 560), (1760, 700), (1650, 820), (1560, 760), (1540, 900),
                     (1640, 1000), (1600, 1110)], "Orange", 52, name="Ruban orange"))
    ill.append(line([(-30, 900), (120, 980), (260, 920), (360, 1010), (470, 1120)], "Ciel", 34, name="Ruban ciel"))
    ill.append(cloud(470, 190, 220))
    ill.append(flower(1560, 190, 115, "Orange"))
    ill.append(star(230, 800, 115, "Jaune", rot=-80))
    ill.append(carrot(1340, 880, 270))
    ill.append(heart(1770, 300, 86, "Rouge", rot=12))
    ill.append(flower(1000, 930, 44, "Rose", name="Petite fleur"))
    ill.append(confetti([(150, 520, 12, "Bleu"), (380, 420, 9, "Rose"), (700, 140, 10, "Jaune"), (1180, 160, 8, "Bleu"),
                         (1310, 300, 12, "Rouge"), (1700, 620, 10, "Jaune"), (1200, 1000, 9, "Ciel"),
                         (780, 960, 12, "Orange"), (560, 990, 8, "Rouge"), (1880, 120, 9, "Ciel"),
                         (90, 640, 7, "Orange"), (1810, 960, 11, "Bleu")]))
    x, y, w, h = cell(1, 2, 10, 1)
    txt.append(text(x, y + 10, w, 40, [("Etiquette", "SCÉNOGRAPHIE DE VITRINE",
                                        {"Justification": "CenterAlign", "PointSize": 20, "FillColor": "Orange"})],
                    name="Surtitre"))
    x, y, w, h = cell(1, 3, 10, 2)
    txt.append(text(x, y - 30, w, h + 30, [("Titre XL", "PROMENADE", {"PointSize": 150, "Leading": 150}),
                                            ("Titre", "SAINTE-CATHERINE", {"PointSize": 72, "Leading": 80,
                                                                           "Justification": "CenterAlign"})],
                    name="Titre", valign="CenterAlign"))
    x, y, w, h = cell(2, 5, 8, 1)
    txt.append(text(x, y + 20, w, h, [("Chapeau", "La parade des sourires — une vitrine qui donne le sourire, Bordeaux",
                                       {"Justification": "CenterAlign", "PointSize": 30})], name="Sous-titre"))
    x, y, w, h = cell(3, 6, 6, 1)
    txt.append(text(x, y + 20, w, 40, [("Etiquette", "PROJET INDIVIDUEL  ·  B3  ·  2026",
                                        {"Justification": "CenterAlign", "PointSize": 18})], name="Mention projet"))
    return bg, ill, txt


def page_sommaire():
    bg, ill, txt = [background()], [], []
    x, y, w, h = cell(0, 0, 5, 8)
    bg.append(rect(0, 0, x + w + 48, H, fill="Ciel", name="Panneau photo"))
    fr, lab = photo(x, y, w, h, "La Promenade Sainte-Catherine, vue depuis la rue", fill="BleuPale")
    ill.append(fr)
    txt.append(lab)
    ill.append(cloud(x + w - 30, y + 70, 210, "Blanc", name="Nuage blanc"))
    ill.append(heart(x + 60, y + h - 40, 120, "Rouge", rot=-10))
    ill.append(star(x + w + 10, y + h - 150, 64, "Jaune"))
    ill.append(confetti([(x + w + 40, 300, 10, "Rose"), (x + w + 60, 620, 9, "Bleu"), (40, 960, 8, "Orange")]))
    tx, ty, tw, th = cell(6, 0, 6, 1)
    txt.append(text(tx, ty, tw, th + 20, [("Titre", "SOMMAIRE", {"PointSize": 72, "Leading": 80})], name="Titre"))
    entries = [
        ("01", "Contexte", "La Promenade Sainte-Catherine, la rue, les passants et l’enjeu de la vitrine.", "Orange", "03"),
        ("02", "Concept", "La parade des sourires : des personnages qui invitent à entrer.", "Rose", "04"),
        ("03", "Maquette", "Élévation de la vitrine, éléments, matériaux et photos de maquette.", "Bleu", "05"),
    ]
    for i, (num, title, desc, col, page) in enumerate(entries):
        cx, cy, cw, ch = cell(6, 1 + i * 2, 1, 2)
        ill.append(oval(cx + cw / 2 + 10, cy + ch / 2 + 20, 80, fill=col, name=f"Pastille {num}"))
        txt.append(text(cx - 30, cy + ch / 2 - 20, cw + 80, 80, [("Numero", num)], name=f"Numéro {num}",
                        valign="CenterAlign"))
        ex, ey, ew, eh = cell(8, 1 + i * 2, 4, 2)
        txt.append(text(ex, ey + 40, ew, eh - 20, [("Titre", title.upper(), {"PointSize": 46, "Leading": 54}),
                                                   ("Texte", desc)], name=f"Entrée {title}"))
        txt.append(text(ex, ey + 56, ew, 30, [("Folio", f"P. {page}", {"Justification": "RightAlign",
                                                                        "FillColor": col})], name=f"Page {title}"))
        if i < 2:
            lx, ly, lw, _ = cell(6, 3 + i * 2, 6, 1)
            ill.append(rect(lx, ly + 20, lw, 2, fill="Teal", name="Filet"))
    return bg, ill, txt


def page_contexte():
    bg, ill, txt = [background()], [], []
    x, y, w, h = cell(0, 0, 5, 8)
    bg.append(rect(0, 0, x + w + 48, H, fill="BleuPale", name="Panneau photo"))
    fr, lab = photo(x, y, w, cell(0, 0, 1, 5)[3], "Les allées à ciel ouvert de la Promenade", fill="Ciel")
    ill.append(fr)
    txt.append(lab)
    sx, sy, sw_, sh = cell(0, 5, 2, 3)
    fr, lab = photo(sx, sy, sw_, sh, "Entrée côté rue Sainte-Catherine", fill="Ciel", radius=24)
    ill.append(fr)
    txt.append(lab)
    sx, sy, sw_, sh = cell(2, 5, 3, 3)
    fr, lab = photo(sx, sy, sw_, sh, "La vitrine existante, état des lieux", fill="Ciel", radius=24)
    ill.append(fr)
    txt.append(lab)
    ill.append(flower(x + w - 10, y + 20, 56, "Orange"))
    x, y, w, h = cell(6, 0, 6, 2)
    txt.append(text(x, y, w, h, [("Etiquette", "01 — CONTEXTE", {"FillColor": "Orange"}),
                                 ("Titre", "UNE PROMENADE AU CŒUR DE LA RUE", {"PointSize": 52, "Leading": 60})],
                    name="Titre"))
    x, y, w, h = cell(6, 2, 6, 3)
    txt.append(text(x, y, w, h, [
        ("Texte", "La Promenade Sainte-Catherine est un centre commercial à ciel ouvert, inauguré en octobre 2015 "
                  "au cœur de Bordeaux, entre la rue Sainte-Catherine et la rue de la Porte-Dijeaux. Ses allées "
                  "piétonnes réunissent une trentaine d’enseignes, des concept stores et des terrasses."),
        ("Texte", "Elle s’ouvre sur la rue Sainte-Catherine, l’une des plus longues rues piétonnes commerçantes "
                  "d’Europe : un flux continu de familles, d’étudiants et de touristes passe chaque jour devant "
                  "sa vitrine.", {"SpaceBefore": 14}),
    ], name="Texte contexte"))
    keys = [("2015", "ouverture de la Promenade"),
            ("≈ 30", "enseignes dans les allées"),
            ("1,2 KM", "de rue Sainte-Catherine")]
    for i, (k, d) in enumerate(keys):
        kx, ky, kw, kh = cell(6 + 2 * i, 5, 2, 1)
        txt.append(text(kx, ky - 10, kw, kh + 30, [("Chiffre", k, {"PointSize": 40, "Leading": 46}),
                                                   ("Legende", d)], name=f"Chiffre-clé {i+1}"))
    x, y, w, h = cell(6, 6, 6, 2)
    ill.append(rect(x, y + 10, w, h - 30, fill="Blanc", radius=28, name="Encadré enjeu"))
    enjeu = text(x + 32, y + 30, w - 64, h - 70, [("Texte", "")], name="Enjeu", valign="CenterAlign")
    enjeu["runs"] = [[("L’enjeu : ", {"FontStyle": "ExtraBold", "FillColor": "Orange"}),
                      ("arrêter les passants de la rue Sainte-Catherine et leur donner envie d’entrer dans la "
                       "Promenade — en parlant à la fois aux enfants et aux parents.", {})]]
    txt.append(enjeu)
    ill.append(star(x + w - 10, y + 10, 46, "Jaune"))
    return bg, ill, txt


def page_concept():
    bg, ill, txt = [background()], [], []
    x, y, w, h = cell(0, 0, 9, 1)
    txt.append(text(x, y, w, h + 30, [("Etiquette", "02 — CONCEPT", {"FillColor": "Rose"}),
                                      ("Titre", "LA PARADE DES SOURIRES", {"PointSize": 66, "Leading": 76})],
                    name="Titre"))
    x, y, w, h = cell(0, 1, 8, 2)
    txt.append(text(x, y + 20, w, h, [
        ("Chapeau", "Une parade de personnages colorés sort de la vitrine et défile vers l’entrée de la Promenade. "
                    "De grands rubans les relient, guident le regard du passant et le mènent jusqu’à la porte.")],
                    name="Chapeau"))
    pillars = [
        ("COULEUR", "Des aplats vifs sur fond crème : la vitrine se repère de loin, au milieu des façades en pierre.",
         "Orange", lambda cx, cy: flower(cx, cy, 52, "Jaune")),
        ("ÉCHELLE", "Des personnages géants et deux hauteurs de lecture : une pour l’enfant, une pour l’adulte.",
         "Rose", lambda cx, cy: heart(cx, cy, 104, "Rouge")),
        ("MOUVEMENT", "Rubans peints et mobiles suspendus qui bougent avec l’air de la porte : la vitrine vit.",
         "Bleu", lambda cx, cy: cloud(cx, cy + 6, 120, "Ciel")),
    ]
    for i, (t, d, col, ch) in enumerate(pillars):
        px, py, pw, ph = cell(3 * i, 3, 3, 2)
        cx, cy = px + 100, py + ph / 2 + 10
        ill.append(oval(cx, cy, 92, fill=col, name=f"Pastille {t.lower()}"))
        ill.append(ch(cx, cy))
        tx, ty, tw, th = cell(3 * i, 5, 3, 2)
        txt.append(text(tx, ty - 10, tw, th, [("Titre S", t), ("Texte", d, {"SpaceBefore": 8})],
                        name=f"Pilier {t.lower()}"))
    # planche d'inspiration : 3 blocs photo
    for i, lab_ in enumerate(("Inspiration 1", "Inspiration 2", "Inspiration 3")):
        px, py, pw, ph = cell(3 * i, 7, 3, 1)
        fr, lab = photo(px, py - 10, pw, ph + 20, lab_, radius=20)
        ill.append(fr)
        txt.append(lab)
    x, y, w, h = cell(9, 0, 3, 8)
    bg.append(rect(x - 30, 0, W - x + 30, H, fill="BleuPale", name="Panneau charte"))
    txt.append(text(x, y, w, 30, [("Etiquette", "PALETTE")], name="Titre palette"))
    sw = ["Teal", "Orange", "Rose", "Jaune", "Rouge", "Ciel", "Bleu", "Lilas"]
    for i, c in enumerate(sw):
        cx = x + 45 + (i % 4) * 100
        cy = y + 90 + (i // 4) * 110
        ill.append(oval(cx, cy, 38, fill=c, name=f"Pastille {c}"))
        txt.append(text(cx - 50, cy + 42, 100, 22, [("Etiquette", c.upper(),
                                                      {"Justification": "CenterAlign", "PointSize": 11})],
                        name=f"Nom {c}"))
    ty = y + 340
    txt.append(text(x, ty, w, 30, [("Etiquette", "TYPOGRAPHIE")], name="Titre typographie"))
    txt.append(text(x, ty + 40, w, 210, [
        ("Titre", "Aa", {"PointSize": 88, "Leading": 96}),
        ("Legende", "Dela Gothic One — titres"),
        ("Texte", "Ronde, massive, enfantine.", {"PointSize": 17, "Leading": 22}),
    ], name="Spécimen titres"))
    txt.append(text(x, ty + 260, w, 210, [
        ("Chapeau", "Aa", {"PointSize": 80, "Leading": 90}),
        ("Legende", "Nunito — textes"),
        ("Texte", "Lisible et douce, du Regular à l’ExtraBold.", {"PointSize": 17, "Leading": 22}),
    ], name="Spécimen textes"))
    ill.append(star(x + w - 30, y + h - 40, 50, "Jaune"))
    return bg, ill, txt


def page_maquette():
    bg, ill, txt = [background()], [], []
    x, y, w, h = cell(0, 0, 9, 1)
    txt.append(text(x, y - 6, w, h + 20, [("Etiquette", "03 — MAQUETTE", {"FillColor": "Bleu"}),
                                          ("Titre", "ÉLÉVATION DE LA FAÇADE")], name="Titre"))
    fx, fy, fw, fh = cell(0, 1, 9, 7)
    M = 210.0                      # px par mètre (échelle 1:… de la façade)
    ground = fy + fh - 40
    glass_bottom = ground - 0.3 * M
    glass_top = glass_bottom - 2.6 * M
    gx = fx + 70
    gw = 4.0 * M                   # 900
    door_x = gx + gw + 40
    door_w = 1.0 * M
    # --- façade en pierre
    bg.append(rect(fx, fy, fw, fh, fill="Pierre", name="Façade pierre"))
    for i in range(1, 6):
        bg.append(rect(fx, fy + i * fh / 6, fw, 2, fill="PierreOmbre", name="Joint de pierre"))
    bg.append(rect(fx - 20, ground, fw + 40, 10, fill="Teal", name="Sol trottoir"))
    # enseigne
    ill.append(rect(gx, fy + 18, door_x + door_w - gx, 74, fill="Teal", radius=37, name="Enseigne"))
    txt.append(text(gx, fy + 18, door_x + door_w - gx, 74, [("Titre S", "LA PARADE DES SOURIRES", {"FillColor": "Creme",
                                                                                     "Justification": "CenterAlign",
                                                                                     "PointSize": 34})],
                    name="Texte enseigne", valign="CenterAlign"))
    ill.append(flower(gx + 60, fy + 55, 26, "Orange", name="Fleur enseigne"))
    ill.append(heart(door_x + door_w - 60, fy + 55, 44, "Rouge", name="Coeur enseigne"))
    # baie vitrée
    bg.append(rect(gx - 14, glass_top - 14, gw + 28, glass_bottom - glass_top + 28, fill="Teal", radius=10,
                   name="Cadre vitrine"))
    bg.append(rect(gx, glass_top, gw, glass_bottom - glass_top, fill="BleuPale", name="Fond de vitrine"))
    bg.append(rect(gx, glass_bottom - 0.12 * M, gw, 0.12 * M, fill="Bois", name="Plancher de vitrine"))
    # 1 — rubans peints au fond
    ill.append(line([(gx + 30, glass_top + 120), (gx + 200, glass_top + 40), (gx + 360, glass_top + 170),
                     (gx + 560, glass_top + 60), (gx + 760, glass_top + 200), (gx + gw - 10, glass_top + 120)],
                    "Rose", 30, name="Ruban peint rose"))
    ill.append(line([(gx + 20, glass_top + 420), (gx + 230, glass_top + 330), (gx + 430, glass_top + 450),
                     (gx + 650, glass_top + 340), (gx + gw - 20, glass_top + 440)], "Orange", 34,
                    name="Ruban peint orange"))
    ill.append(confetti([(gx + 120, glass_top + 260, 9, "Bleu"), (gx + 470, glass_top + 240, 8, "Jaune"),
                         (gx + 820, glass_top + 280, 10, "Rose"), (gx + 300, glass_top + 300, 7, "Rouge"),
                         (gx + 640, glass_top + 120, 8, "Bleu")]))
    # 2 — nuage-mobile suspendu
    mcx = gx + 470
    ill.append(line([(mcx - 60, glass_top), (mcx - 60, glass_top + 70)], "Encre", 1.5, smooth_=False, name="Fil"))
    ill.append(line([(mcx + 60, glass_top), (mcx + 60, glass_top + 70)], "Encre", 1.5, smooth_=False, name="Fil"))
    ill.append(cloud(mcx, glass_top + 120, 230, "Ciel", name="Nuage-mobile"))
    ill.append(line([(gx + 760, glass_top), (gx + 760, glass_top + 120)], "Encre", 1.5, smooth_=False, name="Fil"))
    ill.append(heart(gx + 760, glass_top + 160, 70, "Rouge", rot=8, name="Coeur suspendu"))
    # 4 — podiums + mannequins
    floor = glass_bottom - 0.12 * M
    pods = [(gx + 300, 0.2, 150, "Jaune", 1.05, "Blanc", "fleur", "Bleu"),
            (gx + 480, 0.4, 160, "Rose", 1.15, "Jaune", "coeur", "Teal"),
            (gx + 650, 0.28, 150, "Orange", 0.95, "Ciel", "etoile", "Bleu")]
    for i, (pcx, ph_m, pw, pcol, kh_m, shirt, motif, pants) in enumerate(pods):
        ph = ph_m * M
        ill.append(rect(pcx - pw / 2, floor - ph, pw, ph, fill=pcol, radius=18, name=f"Podium {i+1}"))
        ill.append(kid(pcx, floor - ph, kh_m * M, shirt, motif, pants, name=f"Mannequin {i+1}"))
    # 3 — fleur géante
    fcx = gx + 130
    ill.append(rect(fcx - 7, floor - 1.8 * M + 90, 14, 1.8 * M - 90, fill="Vert", name="Tige"))
    ill.append(oval(fcx + 38, floor - 120, 40, 16, fill="Vert", rot=-25, name="Feuille"))
    ill.append(oval(fcx - 38, floor - 210, 40, 16, fill="Vert", rot=25, name="Feuille"))
    ill.append(flower(fcx, floor - 1.8 * M + 90, 92, "Orange", name="Fleur géante"))
    # 5 — étoile à hauteur d'enfant
    ill.append(star(gx + gw - 60, floor - 62, 56, "Jaune", name="Etoile au sol"))
    # porte + vitrophanie (6)
    bg.append(rect(door_x - 12, glass_top - 14, door_w + 24, ground - glass_top + 14, fill="Teal", radius=10,
                   name="Cadre porte"))
    bg.append(rect(door_x, glass_top, door_w, ground - glass_top, fill="Ciel", name="Porte vitrée"))
    ill.append(rect(door_x + door_w - 34, glass_top + 300, 12, 120, fill="Teal", radius=6, name="Poignée"))
    ill.append(oval(door_x + door_w / 2, glass_top + 170, 82, fill="Blanc", name="Vitrophanie"))
    txt.append(text(door_x + door_w / 2 - 74, glass_top + 120, 148, 100,
                    [("Titre S", "ENTRE, SOURIS !", {"PointSize": 22, "Leading": 26, "Justification": "CenterAlign",
                                                     "FillColor": "Rose"})],
                    name="Texte vitrophanie", valign="CenterAlign"))
    # lignes de regard
    for hm, lab, col in ((1.6, "ADULTE\u20281,60 M", "Teal"), (1.0, "ENFANT\u20281,00 M", "Rose")):
        ly = ground - hm * M
        ill.append(line([(fx + 50, ly), (fx + fw - 6, ly)], col, 2, smooth_=False, name=f"Ligne {lab}"))
        lx0, lw0 = door_x + door_w + 22, fx + fw - door_x - door_w - 34
        ill.append(rect(lx0, ly - 52, lw0, 46, fill="Blanc", radius=12, name="Pastille regard"))
        txt.append(text(lx0, ly - 52, lw0, 46, [("Etiquette", lab, {"FillColor": col, "PointSize": 11,
                                                                   "Leading": 14, "Justification": "CenterAlign"})],
                        name="Regard " + lab.split("\u2028")[0].lower(), valign="CenterAlign"))
    # cotes
    cy_ = ground + 22
    ill.append(line([(gx, cy_), (gx + gw, cy_)], "Teal", 2, smooth_=False, name="Cote largeur"))
    for xx in (gx, gx + gw):
        ill.append(line([(xx, cy_ - 10), (xx, cy_ + 10)], "Teal", 2, smooth_=False, name="Repère cote"))
    txt.append(text(gx + gw / 2 - 80, cy_ + 6, 160, 24, [("Etiquette", "4,00 M", {"Justification": "CenterAlign"})],
                    name="Valeur largeur"))
    vx = fx + 34
    ill.append(line([(vx, glass_top), (vx, glass_bottom)], "Teal", 2, smooth_=False, name="Cote hauteur"))
    for yy in (glass_top, glass_bottom):
        ill.append(line([(vx - 10, yy), (vx + 10, yy)], "Teal", 2, smooth_=False, name="Repère cote"))
    txt.append(text(vx + 8, glass_top - 30, 80, 24, [("Etiquette", "2,60 M", {"PointSize": 12})],
                    name="Valeur hauteur"))
    # repères numérotés
    marks = [(1, gx + 200, glass_top + 40), (2, mcx + 120, glass_top + 80), (3, fcx + 90, floor - 1.8 * M + 30),
             (4, gx + 480, floor - 0.4 * M + 28), (5, gx + gw - 130, floor - 120), (6, door_x + door_w / 2, glass_top + 270)]
    for n, mx_, my_ in marks:
        ill.append(oval(mx_, my_, 20, fill="Teal", stroke="Blanc", sw=3, name=f"Repère {n}"))
        txt.append(text(mx_ - 20, my_ - 20, 40, 40, [("Etiquette", str(n), {"FillColor": "Blanc", "PointSize": 18,
                                                                           "Justification": "CenterAlign",
                                                                           "Tracking": 0})],
                        name=f"Numéro repère {n}", valign="CenterAlign"))
    # --- légende (colonne droite)
    lx, ly, lw, lh = cell(9, 1, 3, 4)
    legend = [
        ("Rubans peints", "Fresque au fond, elle guide l’œil vers la porte."),
        ("Nuage-mobile", "PVC expansé suspendu par fils nylon."),
        ("Fleur géante", "1,80 m, contreplaqué peint."),
        ("Podiums arrondis", "3 hauteurs pour les pièces des enseignes."),
        ("Étoile au sol", "À hauteur d’enfant (ligne rose)."),
        ("Vitrophanie", "« Entre, souris ! » sur la porte."),
    ]
    paras = []
    for i, (t, d) in enumerate(legend):
        paras.append(("Legende", f"{i+1}  {t.upper()}", {"SpaceBefore": 0 if i == 0 else 10, "FillColor": "Bleu"}))
        paras.append(("Texte", d, {"PointSize": 17, "Leading": 22}))
    txt.append(text(lx, ly, lw, lh + 20, paras, name="Légende maquette"))
    # photo de la maquette en volume
    px, py, pw, ph = cell(9, 5, 3, 3)
    fr, lab = photo(px, py, pw, ph, "Maquette en volume (échelle 1:20)", radius=24)
    ill.append(fr)
    txt.append(lab)
    return bg, ill, txt


PAGES = [("Couverture", page_cover), ("Sommaire", page_sommaire), ("Contexte", page_contexte),
         ("Concept", page_concept), ("Maquette", page_maquette)]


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
    html = (f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Promenade Sainte-Catherine — aperçu</title><style>{fonts}'
            f'@page{{size:{W}px {H}px;margin:0}}body{{margin:0;background:#333}}'
            f'.p{{width:{W}px;height:{H}px;page-break-after:always;overflow:hidden}}'
            f'.p svg{{display:block}}</style></head><body>'
            + "".join(f'<div class="p">{p}</div>' for p in pages) + "</body></html>")
    name = "apercu_grille.html" if with_grid else "apercu.html"
    with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    out = os.path.join(HERE, "..", "Promenade_Sainte-Catherine_vitrine.idml")
    build_idml(out)
    build_preview(os.path.join(HERE, "preview"), False)
    build_preview(os.path.join(HERE, "preview"), True)
    print("ok", os.path.abspath(out))
