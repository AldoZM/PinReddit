# Blink for big round eyes (01, 02, 15): erase the whole filled eye, keep the pixels that are
# also the edge of hair/background, drop leftover dots, then draw the lid.
import numpy as np, cv2
from scipy.ndimage import binary_fill_holes
from caras import K, SKIN, EYE, INTERIOR, HAIR, biggest

def silhouette(a, box):
    x0, y0, x1, y1 = box
    inside = np.zeros(a.shape, bool); inside[y0:y1 + 1, x0:x1 + 1] = True
    core = biggest(np.isin(a, list(INTERIOR)) & inside)
    ring = cv2.dilate(core.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2).astype(bool)
    ring &= inside & np.isin(a, list(EYE))
    return binary_fill_holes(core | ring) & inside

def smooth_line(p, x0, x1, ys, thick_mid=2):
    """Draw a gap-free line through (x, ys[x]); 2 px thick in the middle, 1 at the ends."""
    prev = None
    for x in range(x0, x1 + 1):
        y = ys[x]
        e = (x - x0) / max(1, x1 - x0)
        t = thick_mid if 0.12 < e < 0.88 else 1
        p[y:y + t, x] = K
        if prev is not None and abs(y - prev) > 1:       # close vertical gaps
            lo, hi = sorted((y, prev)); p[lo:hi + 1, x] = K
        prev = y

def big_eye_patch(a, boxes, level):
    p = np.zeros_like(a)
    edge_of = cv2.dilate((np.isin(a, list(HAIR)) | (a == 0)).astype(np.uint8),
                         np.ones((3, 3), np.uint8)).astype(bool)
    for box in boxes:
        s = silhouette(a, box)
        rows = np.where(s.any(1))[0]; xs = np.where(s.any(0))[0]
        x0, x1 = xs.min(), xs.max()
        top, bot = rows.min(), rows.max()
        cy, h = (top + bot) / 2, bot - top
        keep = s & edge_of & (a == K)
        xm, hw = (x0 + x1) / 2, max(1, (x1 - x0) / 2)
        if level == "medio":
            # upper lid: a soft arch across the middle of the eye; erase what is above it
            ys = {x: int(round(cy - 0.12 * h * (1 - ((x - xm) / hw) ** 2))) for x in range(x0, x1 + 1)}
            for x in range(x0, x1 + 1):
                for y in np.where(s[:, x])[0]:
                    if y < ys[x] and not keep[y, x]: p[y, x] = SKIN
            smooth_line(p, x0, x1, ys)
        else:
            # closed: whole eye erased, lid is a soft U a bit under the middle
            for y, x in zip(*np.nonzero(s)):
                if not keep[y, x]: p[y, x] = SKIN
            ys = {x: int(round(cy + 0.08 * h + 0.14 * h * (1 - ((x - xm) / hw) ** 2))) for x in range(x0, x1 + 1)}
            smooth_line(p, x0, x1, ys)
    # drop leftover outline bits: small dark blobs that are not the new lid and do not touch hair/background
    lid = (p == K)
    out = a.copy(); out[p != 0] = p[p != 0]
    for box in boxes:
        x0, y0, x1, y1 = box
        win = np.zeros(a.shape, bool); win[max(0, y0 - 2):y1 + 3, max(0, x0 - 2):x1 + 3] = True
        n, lab, st, _ = cv2.connectedComponentsWithStats(((out == K) & win).astype(np.uint8), connectivity=8)
        for k in range(1, n):
            comp = lab == k
            if (comp & lid).any() or (comp & edge_of).any(): continue
            if st[k, cv2.CC_STAT_AREA] < 10:
                p[comp] = SKIN
    return p
