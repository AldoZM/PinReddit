# Blink + talk frames for every Rubi face, drawn only over the parts that move.
# Rules from Aldo's edit of face 04: upper lip fixed, the jaw drops 1 row (half) or 2 rows (open,
# tongue right under the upper lip); less is more.
import numpy as np
from PIL import Image
import cv2

DIR = r"D:/Codigo Abierto/PinReddit/Mascota/Rubi/pixel/caras/"
K, SKIN, TONGUE = 1, 29, 21
SKINS = {29, 25, 28}                          # skin, skin shade, blush
EYE = {1, 2, 3, 4, 8, 14, 19, 22, 24, 27, 30}  # outline, iris, whites, eye greys

# box = (x0, y0, x1, y1) inclusive. mouth kind: "linea" (closed line) or "abierta" (already open)
FACES = {
    "01_sorprendida":        dict(eyes=[(23, 34, 39, 54), (44, 33, 61, 52)], mouth=("abierta", (37, 53, 49, 66))),
    "02_boba":               dict(eyes=[(13, 37, 39, 57), (41, 27, 61, 49)], mouth=("abierta", (18, 50, 58, 79)), cut=65),
    "03_burlona":            dict(eyes=[(14, 52, 31, 63), (32, 48, 49, 61)], mouth=("abierta", (22, 61, 50, 72))),
    "04_neutral":            dict(eyes=[(23, 38, 36, 47), (44, 38, 58, 47)], mouth=("linea", (34, 50, 46, 56))),
    "05_mirada_fija":        dict(eyes=[(19, 36, 37, 51), (43, 34, 59, 50)], mouth=("linea", (33, 50, 44, 56))),
    "06_sospechosa":         dict(eyes=[(33, 35, 49, 48), (54, 35, 63, 48)], mouth=("linea", (46, 49, 56, 55))),
    "07_molesta":            dict(eyes=[(27, 38, 45, 49), (48, 37, 64, 48)], mouth=("linea", (40, 48, 53, 54))),
    "08_desinteresada":      dict(eyes=[(19, 39, 37, 49), (42, 37, 59, 49)], mouth=("linea", (35, 51, 45, 57))),
    "09_presumida":          dict(eyes=[(19, 37, 37, 47), (39, 37, 57, 47)], mouth=("linea", (33, 50, 45, 56))),
    "10_cool":               dict(eyes=[], mouth=("linea", (28, 49, 40, 55))),
    "11_sospechosa_de_lado": dict(eyes=[(33, 35, 50, 51), (54, 35, 63, 49)], mouth=("linea", (42, 51, 52, 57))),
    "12_riendo":             dict(eyes=[], mouth=("abierta", (18, 39, 60, 62))),
    "15_curiosa":            dict(eyes=[(33, 29, 66, 58)], mouth=None),
    "16_dulce":              dict(eyes=[(20, 36, 38, 53), (42, 36, 58, 53)], mouth=("linea", (31, 49, 47, 56))),
}

def load(name):
    im = Image.open(f"{DIR}rubi_cara_{name}.png")
    return np.array(im), im.getpalette()

def biggest(mask):
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    if n < 2: return mask & False
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    return lab == k

def box_mask(a, box, colors):
    x0, y0, x1, y1 = box
    m = np.zeros(a.shape, bool)
    sub = np.isin(a[y0:y1 + 1, x0:x1 + 1], list(colors))
    m[y0:y1 + 1, x0:x1 + 1] = biggest(sub)
    return m

INTERIOR = {30, 22, 24, 27, 14, 19}            # whites, iris, eye greys
HAIR = {5, 6, 7, 10, 12, 15, 16, 17, 20}

def eye_region(a, box):
    """Eye pixels: the eyeball (whites/iris) plus the dark lash/outline right around it,
    minus dark pixels that touch hair (those are hair outlines)."""
    x0, y0, x1, y1 = box
    inside = np.zeros(a.shape, bool)
    inside[y0:y1 + 1, x0:x1 + 1] = True
    core = biggest(np.isin(a, list(INTERIOR)) & inside)
    grown = cv2.dilate(core.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2).astype(bool)
    hair = cv2.dilate(np.isin(a, list(HAIR)).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    dark = grown & inside & np.isin(a, list(EYE)) & ~hair
    return core | dark

def eye_patch(a, boxes, level):
    p = np.zeros_like(a)
    for box in boxes:
        m = eye_region(a, box)
        xs = np.where(m.any(0))[0]
        if not len(xs): continue
        x0, x1 = xs.min(), xs.max()
        for x in range(x0, x1 + 1):
            ys = np.where(m[:, x])[0]
            if not len(ys): continue
            top, bot = ys.min(), ys.max()
            if level == "medio":
                lid = top + (bot - top) // 2
                for y in ys:
                    if y < lid: p[y, x] = SKIN
                p[lid:lid + 2, x] = K
            else:
                for y in ys: p[y, x] = SKIN
                e = (x - x0) / max(1, x1 - x0)
                thick = 2 if 0.15 < e < 0.85 else 1
                p[bot - 2:bot - 2 + thick, x] = K
    return p

def mouth_line_patch(a, box, level):
    """Closed mouth: the line stays, the jaw drops under it (Aldo's 04 rule)."""
    m = box_mask(a, box, {K})
    xs = np.where(m.any(0))[0]
    p = np.zeros_like(a)
    if len(xs) == 0: return p
    x0, x1 = xs.min(), xs.max()
    for x in range(x0, x1 + 1):
        ys = np.where(m[:, x])[0]
        if not len(ys): continue
        y = ys.max()
        inner = x0 < x < x1
        if level == "media" and inner:
            p[y + 1, x] = K
        if level == "abierta":
            p[y + 1, x] = TONGUE if inner else K
            if inner: p[y + 2, x] = K
    return p

MOUTH = {1, 2, 3, 4, 8, 14, 19, 21, 24, 27, 30}

def mouth_open_patch(a, box, rows, cut=None):
    """Already open mouth: the lower jaw (below `cut`) rises `rows` px (closes a bit)."""
    m = box_mask(a, box, MOUTH)
    ys = np.where(m.any(1))[0]
    p = np.zeros_like(a)
    if len(ys) == 0 or rows == 0: return p
    if cut is None: cut = (ys.min() + ys.max()) // 2
    out = a.copy()
    for x in np.where(m.any(0))[0]:
        col = np.where(m[:, x])[0]
        low = col[col > cut]
        if not len(low): continue
        for y in low:                     # move the jaw part up
            out[y - rows, x] = a[y, x]
        for y in low[-rows:]:             # vacated bottom becomes skin
            out[y, x] = SKIN
    diff = out != a
    p[diff] = out[diff]
    p[(p == 0) & diff] = SKIN
    return p

def compose(a, *patches):
    out = a.copy()
    for q in patches:
        if q is None: continue
        out[q != 0] = q[q != 0]
    return out

BIG_EYES = {"01_sorprendida", "02_boba", "15_curiosa"}   # round cartoon eyes: smooth lids
MOUTHS_BY_ALDO = True   # Aldo animates the mouths himself; the talk frames stay as his face

# 8 frames like the 04 sample: reposo, parpadeo x3, hablar x4
MS = [1000, 45, 90, 45, 90, 90, 90, 90]
TAGS = [("reposo", 1, 1), ("parpadeo", 2, 4), ("hablar", 5, 8)]

def frames(name):
    a, pal = load(name)
    cfg = FACES[name]
    eyes = cfg["eyes"]
    from ojos_grandes import big_eye_patch
    draw = big_eye_patch if name in BIG_EYES else eye_patch
    blink = {lvl: draw(a, eyes, lvl) if eyes else None for lvl in ("medio", "cerrados")}
    talk = [None, None, None, None]
    if cfg["mouth"] and not MOUTHS_BY_ALDO:
        kind, box = cfg["mouth"]
        if kind == "linea":
            talk = [None, mouth_line_patch(a, box, "media"), mouth_line_patch(a, box, "abierta"),
                    mouth_line_patch(a, box, "media")]
        else:
            c = cfg.get("cut")
            talk = [None, mouth_open_patch(a, box, 1, c), mouth_open_patch(a, box, 2, c), mouth_open_patch(a, box, 1, c)]
    layers = {  # per frame: (ojos patch, boca patch)
        1: (None, None),
        2: (blink["medio"], None), 3: (blink["cerrados"], None), 4: (blink["medio"], None),
        5: (None, talk[0]), 6: (None, talk[1]), 7: (None, talk[2]), 8: (None, talk[3]),
    }
    return a, pal, layers
