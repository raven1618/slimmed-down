"""v26 = v25 + 3-panel collage slides ("tiles": L / C / R clips, one per die-cut panel; optional mid-slide swap). Manuel Ferreira.
v25 = v24 + news wings (shape-fit headline panels, swap at mid-slide) + centre broadcast layer (tab, EN VIVO, ticker). Formento.
Storyboard v5 — "una imagen, una pantalla".
Each slide is ONE image across the whole 19 m screen (the die-cut is a frame over a single scene).
Cycle per slide: image moment -> light born at the subject -> the light pulls the KV green over the centre ->
text in beats (halo + whole-screen glow) -> 45-degree light sweep reveals the next image.
Reuses the tested helpers (light, typography, close card) from storyboard_v3.py.
"""
import os, sys, math, importlib.util, subprocess, numpy as np, cv2
from PIL import Image
cfg = sys.argv[1]; only = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
sys.argv = ["sb", cfg]
spec = importlib.util.spec_from_file_location("sb", "/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/tools/storyboard_v3.py")
sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
C = sb.C; W, H, CX, CY = sb.W, sb.H, sb.CX, sb.CY; XX, YY = sb.XX, sb.YY; FPS, N = 25, 750; OUT = C["out_dir"]
SL = C["slides"]; S5 = next(s for s in sb.SC if s["id"] == "S5")
K = sb.K
VEIL = (np.clip(1 - (np.abs(XX - CX) - 330 * K) / (330 * K), 0, 1) ** 1.3 * 0.93)[..., None]
SCRIM = np.exp(-(((XX - CX) / (520.0 * K)) ** 2 + ((YY - 178 * K) / (230.0 * K)) ** 2) ** 1.6)[..., None]   # soft ellipse behind the copy
TINT = np.float32([10, 60, 28])
# subtle KV green on the side panels: low opacity, a little stronger toward the outer edges, complements the key visual
_edge = np.clip(np.abs(XX - CX) / CX, 0, 1) ** 1.5
SIDE_G = ((sb.MASK["L"] | sb.MASK["R"]).astype(np.float32) * (0.10 + 0.22 * _edge))[..., None]

# ---- video sources: each pano slide plays its Seedance/Topaz clip; the screen strip is cropped from the 21:9 frame
class _Shape:
    def __init__(self, h, w): self.shape = (h, w)
class Clip:
    def __init__(self, path):
        self.cap = cv2.VideoCapture(path); self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.W = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)); self.H = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)); self.pos = 0; self.cache = {}
    def frame(self, i):
        i = max(0, min(self.n - 1, i))
        if i in self.cache: return self.cache[i]
        if i < self.pos or i > self.pos + 60: self.cap.set(cv2.CAP_PROP_POS_FRAMES, i); self.pos = i
        while self.pos < i: self.cap.grab(); self.pos += 1
        ok, fr = self.cap.read(); self.pos += 1
        if len(self.cache) > 6: self.cache.pop(next(iter(self.cache)))
        self.cache[i] = fr; return fr
    def strip(self, i, dy, z=1.0, cx=0.5):
        fr = self.frame(i); IN = 32; hh = self.H * 623 / 1440 / z; ww = (self.W - 2 * IN) / z   # skip the black side border Seedance/Topaz leave
        yc = self.H * (408 + 623 / 2) / 1440 + dy * self.H
        x0 = min(max(cx * self.W - ww / 2, IN), self.W - IN - ww); y0 = min(max(yc - hh / 2, 0), self.H - hh)
        M = np.float32([[ww / W, 0, x0], [0, hh / H, y0]])
        st = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        return cv2.cvtColor(st, cv2.COLOR_BGR2RGB).astype(np.float32), (x0 + ww / 2, y0 + hh / 2, ww, hh)
CLIPS = {s_["id"]: Clip(s_["clip"]) for s_ in SL if "clip" in s_}
import importlib.util as _iu; _sp = _iu.spec_from_file_location("face_dim", "/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/tools/face_dim.py"); FD = _iu.module_from_spec(_sp); _sp.loader.exec_module(FD)

# ---- sync fix (user, Nov 18): a clip must never run out before the outgoing transition ends (it froze on its last frame).
# Each slide is shown from f0 until the next slide's transition is over (~45 frames after f1); slow the clip just enough to cover that.
TAIL_F = 45
def _fit_speed(n, fps, f0, f1, off, sp):
    need = (f1 + TAIL_F - f0) / FPS; avail = n / fps - off - 0.06
    return min(sp, avail / need) if need * sp > avail else sp
for s_ in SL:
    if "clip" in s_:
        c_ = CLIPS[s_["id"]]; s_["speed"] = _fit_speed(c_.n, c_.fps, s_["f0"], s_["f1"], s_.get("clip_off", 0.0), s_.get("speed", 1.0))
_cols = np.where(sb.LOGO_A.max(0) > 0.2)[0]; _cols = _cols[_cols < 400]
sb.LOGO, sb.LOGO_A = sb.LOGO[:, :_cols.max() + 2], sb.LOGO_A[:, :_cols.max() + 2]   # logo cropped to itself -> truly centred

# ---- Seedance light plates (pure black background, screen-blended over the picture)
import subprocess as _sp
sys.path.insert(0, "/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/tools"); from kv_grade import kv_grade, mirror_right
def _load(name, w, h, strip=False, post=None):   # 4K: plates read frame by frame (plates.Plate), same pixels as before
    vf = (f"crop=3776:713:32:467,scale={w}:{h}" if strip else f"crop=iw-64:ih:32:0,scale={w}:{h}")   # drop the black side border of the plates
    g = lambda a: kv_grade(np.clip((a.astype(np.int32) - 6) * 255 // 249, 0, 255).astype(np.uint8))
    return _PL.Plate(C["plates"] + f"/{name}.mp4", w, h, vf, (lambda a: post(g(a))) if post else g)
import plates as _PL
INTRO, BALL = _load("intro", W, H, True), _load("ball", W, H, True, post=lambda a: mirror_right(a, W // 2))
HEXBG = BALL[int(2.7 * 30)].astype(np.float32)          # the ball's hexagon network, held, for the side panels behind Andrés
BIRTH, CLOSE = _load("birth", int(960 * K), int(412 * K)), _load("close", int(960 * K), int(412 * K))
BEAM, HALO, SWEEP = _load("beam", int(1280 * K), int(550 * K)), _load("halo", int(1280 * K), int(550 * K)), _load("sweep", int(1280 * K), int(550 * K))
def _load_outline():   # border clip: warped onto the exact die-cut (ECC-aligned), then the screen strip is cropped (frame by frame)
    A = np.float32(json.load(open(C["plates"] + "/outline_align.json"))["clip_from_ref"])
    fw, fh = 3840, 1648; y0 = round(fh * 408 / 1440); bh = round(fh * 623 / 1440)
    def post(fr):
        fr = cv2.warpAffine(np.ascontiguousarray(fr), A, (fw, fh), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        fr = cv2.resize(fr[y0:y0 + bh], (W, H), interpolation=cv2.INTER_AREA).astype(np.int32)
        return kv_grade(np.clip((fr - 6) * 255 // 249, 0, 255).astype(np.uint8))
    return _PL.Plate(C["plates"] + "/outline.mp4", W, H, None, post)
import json
OUTLINE = _load_outline()
BEAM_Y = 0.54 * 550 * K; CLOSE_C = (0.49 * 960 * K, 0.48 * 412 * K)
_up = np.array([0.958, 0.287]); _cp = np.array([640.0, 311.5]) * K            # sweep lines: direction and a point on the middle line
_ang = math.atan2(1, -1) - math.atan2(_up[1], _up[0])
PL = None
_HT = np.array([0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.6, 2.0, 2.6, 3.0])
_HX = np.array([4, 10, 18, 24, 34, 47, 54, 67, 161, 256, 356, 418, 493, 504, 517, 511, 506, 503]) * K
_HY = np.array([4, 9, 17, 24, 34, 47, 55, 68, 82, 86, 91, 93, 104, 106, 109, 105, 104, 104]) * K
def ring(t): return float(np.interp(t, _HT, _HX)), float(np.interp(t, _HT, _HY))
TR = C["transitions"]
def transition(sl, f):
    """Returns (mask for the new slide or None) and lays the light. Each scene change has its own move."""
    kind, D = TR[sl["id"]]; f0 = sl["f0"]; k = f - f0
    if kind == "slit":      # the intro line splits open like an eye: S1 appears between its two halves
        q = sb.prog(f, f0, f0 + D, sb.eio); h = q * (H / 2 + 30 * K)
        for sg in (-1, 1): put(INTRO, 3.2, np.float32([[1, 0, 0], [0, 1, sg * h]]), 0.9 * (1 - sb.prog(f, f0 + 8, f0 + D + 4)))
        return np.clip((h - np.abs(YY - CY)) / (12 * K) + 0.5, 0, 1)[..., None] if k < D else None
    if kind == "beam":      # one light runs the whole 19 m along the floor line; the next scene follows behind it
        q = sb.prog(f, f0, f0 + D, sb.eio); y = H * C.get("beam_y", 0.84); M = beam_M(np.array([-80 * K, y], np.float32), np.array([W + 80 * K, y], np.float32), 1.0)
        g = 1 - sb.prog(f, f0 + D - 8, f0 + D + 4)
        if k < D: put(BEAM, 0.15 + 1.45 * q, M, g)
        else: put(BEAM, 1.6 + (k - D) * 0.1, M, g)
        head = -80 * K + (W + 160 * K) * q
        return np.clip((head - 30 * K - XX) / (40 * K) + 0.5, 0, 1)[..., None] if k < D else None
    if kind == "iris":      # a hexagon (KV) ignites at the centre and opens outward, revealing the huddle
        q = sb.prog(f, f0, f0 + D, sb.eio); Rh = (6 + 1120 * q) * K
        dx, dy = np.abs(XX - CX), np.abs(YY - CY); hn = np.maximum(dy * 1.1547, dx + dy * 0.57735)    # flat-top hexagon norm
        phi = np.arctan2(YY - CY, XX - CX); rho = 1 + (hn - Rh) / (220.0 * K)
        rx_, ry_ = ring(1.5); fr_ = plate_at(HALO, 1.3 + 0.4 * q)
        mx = (640 * K + rho * rx_ * np.cos(phi)).astype(np.float32); my = (275 * K + rho * ry_ * np.sin(phi)).astype(np.float32)
        lt = cv2.remap(fr_, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32)
        band = np.clip(1 - np.abs(rho - 1) / 0.45, 0, 1)[..., None]
        g_ = 1 - sb.prog(f, f0 + D - 6, f0 + D + 6)
        if g_ > 0: add_light(lt * band * g_)
        if k >= D: return None
        return np.clip((Rh - hn) / (24 * K) + 0.5, 0, 1)[..., None]
    if kind == "sweep":     # three lines on the die-cut angle wipe night into golden hour
        q = sb.prog(f, f0, f0 + D, sb.eio); x0 = sb.lerp(-H, W + H, q)
        if k < D: put(SWEEP, 0.2 + 1.8 * q, sweep_M(x0))
        return np.clip((x0 - (YY - H / 2) - XX) / (10 * K) + 0.5, 0, 1)[..., None] if k < D else None
    if kind == "sweep_r":   # the same three lines, mirrored: they cross right to left
        q = sb.prog(f, f0, f0 + D, sb.eio); x0 = sb.lerp(-H, W + H, q)
        if k < D: put(SWEEP, 0.2 + 1.8 * q, np.float32([[-1, 0, W], [0, 1, 0]]) @ np.vstack([sweep_M(x0), [0, 0, 1]]))
        return np.clip((x0 - (YY - H / 2) - (W - XX)) / (10 * K) + 0.5, 0, 1)[..., None] if k < D else None
    return None
def screen(a, b): return 255.0 - (255.0 - a) * (255.0 - b) / 255.0
def add_light(X):
    global PL
    PL = screen(PL, X)
def plate_at(P, t): return P[int(min(max(round(t * 30), 0), len(P) - 1))]
def put(P, t, M, g=1.0):
    global PL
    if t < 0 or t > len(P) / 30 or g <= 0: return
    X = cv2.warpAffine(plate_at(P, t), M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32) * g
    PL = screen(PL, X)
def centre_M(P, x, y, s, c=None):
    cx, cy = c if c else (P.shape[2] / 2, P.shape[1] / 2)
    return np.float32([[s, 0, x - s * cx], [0, s, y - s * cy]])
def beam_M(a, T, k=0.8):
    D = T - a; nn = np.array([-D[1], D[0]]) / (np.linalg.norm(D) + 1e-6); w = BEAM.shape[2]
    return np.float32([[D[0] / w, k * nn[0], a[0] - k * nn[0] * BEAM_Y], [D[1] / w, k * nn[1], a[1] - k * nn[1] * BEAM_Y]])
def sweep_M(x0, s=0.4):
    c_, s_ = math.cos(_ang) * s, math.sin(_ang) * s; R = np.array([[c_, -s_], [s_, c_]]); tr = np.array([x0, H / 2]) - R @ _cp
    return np.float32([[R[0, 0], R[0, 1], tr[0]], [R[1, 0], R[1, 1], tr[1]]])


# ---- v25: news wings + broadcast layer (Formento). Everything else is the universal teaser format.
NEWS = C.get("news")
if NEWS:
    import news_broadcast as NB
    WL = {}
    for s_ in SL:
        if "news" in s_:
            for side in "LR":
                WL[(s_["id"], side)] = [cv2.resize(cv2.cvtColor(cv2.imread(f"{NEWS['cards']}/wing_{s_['news']}_{side}{k}.png", cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) for k in (1, 2)]
    _XF = np.broadcast_to(XX, (H, W)); WCX = {s: float(_XF[np.asarray(sb.MASK[s]) > 0.5].mean()) for s in "LR"}
def news_wings(sl, f, fr):
    if not NEWS or "news" not in sl: return fr
    mid = (sl["f0"] + sl["f1"]) / 2
    for side in "LR":
        a, b = WL[(sl["id"], side)]
        def push(lay, p):   # slow push on the panel, re-clipped to the wing
            z = 1 + 0.035 * p; M = np.float32([[z, 0, WCX[side] * (1 - z)], [0, z, CY * (1 - z)]])
            o = cv2.warpAffine(lay, M, (W, H)); o[..., 3] *= np.asarray(sb.MASK[side], np.float32); return o
        # swap: old headline fades off (6 f), then the new panel wipes in diagonally along the V (12 f) — never two texts at once
        out_ = np.clip((f - mid) / 6, 0, 1); win_ = np.clip((f - mid - 5) / 12, 0, 1); win_ = win_ * win_ * (3 - 2 * win_)
        lay = push(a, np.clip((f - sl["f0"]) / (mid - sl["f0"] + 15), 0, 1)) * (1 - out_)
        if win_ > 0:
            lb = push(b, np.clip((f - mid) / (sl["f1"] - mid), 0, 1))
            coord = ((XX if side == "L" else W - XX) + 0.6 * (YY - CY)) / (450 * K)
            rev = np.clip((win_ * 1.4 - coord) * 8, 0, 1)[..., None]; lay = lay * (1 - rev) + lb * rev
        al = lay[..., 3:] / 255.0; fr = fr * (1 - al) + lay[..., :3] * al
    return fr
def news_overlay(f, fr):
    if not NEWS: return fr
    k = sb.prog(f, *NEWS["on"]) * (1 - sb.prog(f, *NEWS["off"]))
    if k <= 0: return fr
    sl = slide_of(f); sl = sl if "news" in sl else next(s for s in SL if "news" in s and s["f1"] >= f - 30)
    o = NB.overlay(f / FPS, {"tab1": "ÚLTIMO MOMENTO", "tab2": sl.get("tab2", ""), "ticker": NEWS["ticker"]}, (f - sl["f0"]) / FPS)
    o = cv2.resize(np.array(o), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); al = o[..., 3:] / 255.0 * k
    return fr * (1 - al) + o[..., :3] * al
def draw_text(fr, items, f0, f_out, exit_dir=1, shadow=None):
    sg, sk, sm = shadow or (1.6, 0.5, 0.4); sg = sg * K
    for k, it in enumerate(sorted(items, key=lambda i: abs(i["x"] + i["a"].shape[1] / 2 - CX))):
        fa = f0 + k * 0.9
        if sb.CUR_F < fa: continue
        p = sb.prog(sb.CUR_F, fa, fa + 6, sb.eout); ex = sb.prog(sb.CUR_F, f_out, f_out + 9, lambda q: q * q)
        if ex >= 1: continue
        a = it["a"]; h, w = a.shape; sc = sb.lerp(1.45, 1.0, p); sx = sc * (1 + 2.5 * ex)
        a2 = cv2.resize(a, (max(1, int(w * sx)), max(1, int(h * sc))), interpolation=cv2.INTER_LINEAR)
        if ex > 0: a2 = cv2.blur(a2, (int(1 + 25 * K * ex), 1))
        hh, ww = a2.shape; cx = it["x"] + w / 2 + exit_dir * 140 * K * ex; cy = it["y"] + h / 2
        x0, y0 = int(cx - ww / 2), int(cy - hh / 2); xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + ww), min(H, y0 + hh)
        if xb <= xa or yb <= ya: continue
        al = a2[ya - y0:yb - y0, xa - x0:xb - x0][..., None] * p * (1 - ex)
        sh = np.clip(cv2.GaussianBlur(al[..., 0], (0, 0), sg)[..., None] * sk, 0, sm)   # tight edge shadow for legibility only
        fr[ya:yb, xa:xb] = fr[ya:yb, xa:xb] * (1 - sh) * (1 - al) + sb.COL[it["col"]] * al

def green(t):
    band_x = ((t * 0.16) % 1.4 - 0.2) * W
    return sb.WIDE_BG + sb.WIDE_BM * (0.30 + 0.9 * np.exp(-((XX - band_x) / (160 * K)) ** 2))[..., None]

# ---- v26: 3-panel collage (client: "en cada placa un collage de imágenes"). Each die-cut panel plays its own clip.
TCLIPS = {}
for s_ in SL:
    for side, tl in s_.get("tiles", {}).items():
        for k, src in enumerate(tl if isinstance(tl, list) else [tl]):
            if src["clip"] not in TCLIPS: TCLIPS[src["clip"]] = Clip(src["clip"])
def tile_frame(src, f, sl, side):
    c = TCLIPS[src["clip"]]; tt = src.get("off", 0.0) + (f - sl["f0"]) / FPS * _fit_speed(c.n, c.fps, sl["f0"], sl["f1"], src.get("off", 0.0), src.get("speed", 0.88))
    fr = c.frame(int(round(tt * c.fps))); fr = fr[:, ::-1] if src.get("flip") else fr; IN = 32; fr = fr[:, IN:c.W - IN] if c.W > 1920 else fr
    x0, y0, x1, y1 = sb.BOX[side]; w, h = x1 - x0, y1 - y0
    z = src.get("z", 1.0) * (1 + src.get("push", 0.03) * (f - sl["f0"]) / max(1, sl["f1"] - sl["f0"]))
    fh, fw = fr.shape[:2]; s = max(w / fw, h / fh) * z
    cw, ch = w / s, h / s; cx = src.get("fx", 0.5) * fw; cy = src.get("fy", 0.5) * fh
    xa = min(max(cx - cw / 2, 0), fw - cw); ya = min(max(cy - ch / 2, 0), fh - ch)
    M = np.float32([[cw / w, 0, xa], [0, ch / h, ya]])
    st = cv2.warpAffine(fr, M, (w, h), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    return cv2.cvtColor(st, cv2.COLOR_BGR2RGB).astype(np.float32)
def collage(sl, f):
    out = np.zeros((H, W, 3), np.float32)
    for side in ("L", "C", "R"):
        tl = sl["tiles"][side]
        if isinstance(tl, list):   # swap mid-slide with a 10-frame cross-dissolve
            sw = sl["f0"] + tl[0].get("until", 0.5) * (sl["f1"] - sl["f0"]); a = float(np.clip((f - sw) / 10, 0, 1))
            im = tile_frame(tl[0], f, sl, side) * (1 - a) + (tile_frame(tl[1], f, sl, side) * a if a > 0 else 0)
        else: im = tile_frame(tl, f, sl, side)
        x0, y0, x1, y1 = sb.BOX[side]; m = sb.MASK[side][y0:y1, x0:x1][..., None]
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - m) + im * m
    return out, (W / 2, H / 2, W, H), _Shape(H, W)
def pano(sl, f):
    if "tiles" in sl: return collage(sl, f)
    if "clip" in sl:
        c = CLIPS[sl["id"]]; tt = sl.get("clip_off", 0.0) + (f - sl["f0"]) / FPS * sl.get("speed", 1.0)
        q = sb.prog(f, sl["f0"], sl["f1"], sb.eio); P_ = lambda k, d: sb.lerp(*sl.get(k, [d, d]), q)
        dy_ = float(np.mean([np.interp(tt + o_, [k_[0] for k_ in sl["dy_keys"]], [k_[1] for k_ in sl["dy_keys"]]) for o_ in np.linspace(-0.35, 0.35, 9)])) if "dy_keys" in sl else P_("strip_dy", 0.0)   # head tracking: strip follows the subject
        _sm = lambda key: float(np.mean([np.interp(tt + o_, [k_[0] for k_ in sl[key]], [k_[1] for k_ in sl[key]]) for o_ in np.linspace(-0.35, 0.35, 9)]))
        K_ = lambda key, d: _sm(key) if key in sl else d                 # smoothed: no kinks between keys
        v, vi = c.strip(int(round(tt * c.fps)), dy_, K_("zoom_keys", P_("zoom", 1.0)), K_("cx_keys", P_("cx", 0.5)))   # tracking crop: follows the action
        if "grade" in sl:                                                # per-clip grade match: contrast, black point, saturation, tint (LAB)
            g_ = sl["grade"]; lab = cv2.cvtColor(np.clip(v, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
            lab[..., 0] = (lab[..., 0] - g_.get("Lm", 100)) * g_.get("k", 1.0) + g_.get("Lm", 100) + g_.get("Loff", 0)
            for ch, dk in ((1, "da"), (2, "db")): lab[..., ch] = 128 + (lab[..., ch] - 128) * g_.get("sat", 1.0) + g_.get(dk, 0)
            v = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)
        if "face_dim" in sl: v = FD.apply(sl["id"], v, sl["face_dim"])   # client: darken/blur close-up faces
        return v, vi, _Shape(c.H, c.W)
    p = sb.prog(f, sl["f0"], sl["f1"], sb.eio); img = sb.IMG[sl["img"]]
    v, vi = sb.view(img, (0, 0, W, H), sb.lerp(*sl["s"], p), sb.lerp(sl["c"][0][0], sl["c"][1][0], p), sb.lerp(sl["c"][0][1], sl["c"][1][1], p))
    return v, vi, img
def subject_xy(sl, f, ix, iy): v, vi, img = pano(sl, f); return sb.to_canvas((0, 0, W, H), vi, ix, iy, img)
def slide_of(fr_): return next(s for s in SL if s["f0"] <= fr_ < s["f1"])
def outline(L, f, a, b, inten, t, seed=21):
    p = sb.prog(f, a, b, sb.eio)
    for k, sp in {"C": (CX, 355 * K), "L": (389 * K, 160 * K), "R": (1532 * K, 160 * K)}.items():
        c = sb.CONT[k]; i0 = int(np.argmin(np.hypot(c[:, 0] - sp[0], c[:, 1] - sp[1]))); nn = len(c); half = int(p * nn / 2)
        if half > 2:
            tail = int(nn * 0.16) if p < 1 else half
            sb.ribbon(L, c[[(i0 + j) % nn for j in range(half)]][-tail:], inten, t, strands=4, spread=4, seed=seed)
            sb.ribbon(L, c[[(i0 - j) % nn for j in range(half)]][-tail:], inten, t, strands=4, spread=4, seed=seed + 1)

sys.path.insert(0, "/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/tools")
import close_swap as _cs
CS = _cs.CloseSwap(C, sb, W, H, CX, CY)

def slide_frame(sl, f, t, L, light=True):
    if sl["kind"] == "intro":
        fr = green(t) * sb.MASK["C"][..., None]
        fr = fr * (0.15 + 0.85 * sb.prog(f, 18, 34))
        fr = screen(np.clip(fr, 0, 255), plate_at(INTRO, min(0.15 + f * 0.075, 3.4)).astype(np.float32) * 0.85 * (1 - sb.prog(f, 40, 52)))
        return fr
    if sl["kind"] == "pano":
        v, vi, img = pano(sl, f); sx, sy = sb.to_canvas((0, 0, W, H), vi, *sl["subject"], img)
        a0, a1 = sl["veil"]
        if f < a0: sa = 0.0
        else:   # the light brings a soft translucent shadow behind the copy (no solid panel: the animated image stays the protagonist)
            r = sb.lerp(0, 1150 * K, sb.prog(f, a0, a1, sb.eio)); d = np.hypot(XX - CX, (YY - sl["y_hit"]) * 1.6)
            sa = SCRIM * np.clip((r - d) / (90 * K), 0, 1)[..., None]
        fr = v                                     # no background behind the copy
        g = SIDE_G
        fr = fr * (1 - g) + green(t) * g
        return news_wings(sl, f, fr)
    # close: Andrés (real photo) in the side panels with animated light behind him, corporate card in the centre
    fr = green(t) * sb.MASK["C"][..., None]; sides, _ = sb.side_frame(S5, f)
    for win in ("L", "R"):
        x0, y0, x1, y1 = sb.BOX[win]; m = sb.MASK[win][y0:y1, x0:x1][..., None]; v = sides[win]
        # Andrés: his Seedance clip, keyed; he walks in and settles into the photo pose. Star rays stay fixed behind his final head position.
        pw_ = sb.prog(f, S5["f0"], S5["f1"])
        an = C["andres_anim"]; ci = int(min(max(round((f - S5["f0"]) / FPS * 30) + an.get("off", 0), 0), an["frames"] - 1))   # off: start the speaker clip later (e.g. mid-turn)
        fa = cv2.cvtColor(cv2.imread(f"{an.get('dir_' + win, an['dir'])}/{win}/{ci:03d}.png", cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32)
        v, _ = sb.view(fa[..., :3], (x0, y0, x1, y1), 1.0, 0.5, 0.5); av, _ = sb.view(fa[..., 3] / 255.0, (x0, y0, x1, y1), 1.0, 0.5, 0.5)
        a3 = av[..., None]; dec = cv2.GaussianBlur(v * a3, (0, 0), 2.5 * K) / (cv2.GaussianBlur(av, (0, 0), 2.5 * K)[..., None] + 1e-4)   # edge colour decontamination:
        v = np.where(a3 < 0.97, dec, v)                                                                            # no grey studio rim on the green
        bgm = 1 - a3
        mv, _ = sb.view(sb.WMASK[win], (x0, y0, x1, y1), 1.0, 0.5, 0.5)
        rows = np.where(mv.max(1) > 0.5)[0]; top = rows[0] if len(rows) else 0; hb = min(len(mv), top + int(0.14 * (y1 - y0)))
        cols = np.where(mv[top:hb].max(0) > 0.5)[0]; cxr = cols.mean() if len(cols) else (x1 - x0) * 0.4; cyr = top + 0.11 * (y1 - y0)
        sc_ = 1.0; M_ = np.float32([[sc_, 0, cxr - sc_ * CLOSE_C[0]], [0, sc_, cyr - sc_ * CLOSE_C[1]]])
        ray = cv2.warpAffine(plate_at(CLOSE, ((f - S5["f0"]) / FPS) % 5.9), M_, (x1 - x0, y1 - y0)).astype(np.float32)
        br = 0.82 + 0.12 * math.sin(2 * math.pi * 0.35 * t)
        hx = cv2.warpAffine(HEXBG, np.float32([[1.0 + 0.04 * pw_, 0, -0.04 * pw_ * (x0 + x1) / 2], [0, 1.0 + 0.04 * pw_, -0.04 * pw_ * CY]]), (W, H))[y0:y1, x0:x1]
        bgv = screen(sb.WIDE_BG[y0:y1, x0:x1] * 0.6, hx * br)
        v = np.clip(v, 0, 255) * (1 - bgm) + bgv * bgm
        fr[y0:y1, x0:x1] = fr[y0:y1, x0:x1] * (1 - m) + v * m
    oc = C["outro"]
    if f >= oc["card_in"]:
        la = sb.prog(f, oc["card_in"], oc["card_in"] + 10) * CS.frame_out(f); lw, lh = int(sb.LOGO.shape[1] * 0.62 * K), int(sb.LOGO.shape[0] * 0.62 * K)
        lg = cv2.resize(sb.LOGO, (lw, lh)); al = cv2.resize(sb.LOGO_A, (lw, lh))[..., None] * la; x0, y0 = int(CX - lw / 2), oc["logo_y"]
        fr[y0:y0 + lh, x0:x0 + lw] = fr[y0:y0 + lh, x0:x0 + lw] * (1 - al) + lg * al
        lp = sb.prog(f, oc["card_in"] + 6, oc["card_in"] + 20, sb.eout) * CS.frame_out(f)
        rh = oc.get("rule_half", 230 * K); cv2.line(fr, (int(CX - rh * lp), oc["rule_y"]), (int(CX + rh * lp), oc["rule_y"]), (255, 255, 255), max(1, int(round(K))), cv2.LINE_AA)
    fr = CS.apply(fr, f)   # client Nov 18: name + title to the side panels, event KV in the centre
    if light and f >= 676:   # the light traces the screen's own border around the close (Seedance outline clip)
        put(OUTLINE, 0.3 + (f - 676) * 0.058, np.float32([[1, 0, 0], [0, 1, 0]]), 0.8 * (1 - sb.prog(f, 742, 751)))
    return fr

def src_xy(src, f):
    if src[0] == "pano": return subject_xy(slide_of(f), f, src[1], src[2])
    if src[0] == "abs": return (src[1], src[2])
    _, vin = sb.side_frame(S5, f); return sb.anchor(vin, src[0], src[1], src[2])

def render(f):
    global PL
    sb.CUR_F = f; t = f / FPS; L = np.zeros((H, W, 3), np.float32); PL = np.zeros((H, W, 3), np.float32)
    sl = slide_of(f); fr = slide_frame(sl, f, t, L)
    i = SL.index(sl)
    if sl["id"] in TR and f < sl["f0"] + TR[sl["id"]][1] + 14:
        m = transition(sl, f)
        if m is not None: fr = slide_frame(SL[i - 1], f, t, L, light=False) * (1 - m) + fr * m
    gain = 1.0
    ga = np.zeros((H, W), np.float32)
    for gq in C.get("text_groups", []):
        a_ = sb.prog(f, gq["f_in"], gq["f_in"] + 8) * (1 - sb.prog(f, gq["f_out"] - 4, gq["f_out"] + 6))
        if a_ <= 0: continue
        bx0, by0, bx1, by1 = gq["box"]; cxg, cyg = (bx0 + bx1) / 2, (by0 + by1) / 2
        rxg, ryg = (bx1 - bx0) / 2 + 230 * K, (by1 - by0) / 2 + 95 * K
        d = np.sqrt(((XX - cxg) / rxg) ** 2 + ((YY - cyg) / ryg) ** 2)
        ga = np.maximum(ga, a_ * 0.72 * (1 - np.clip((d - 0.42) / 0.58, 0, 1)) ** 1.4)
    if ga.max() > 0: fr = fr * (1 - ga[..., None])
    fr = news_overlay(f, fr)
    for b in sb.BEATS:
        fi = b["impact"]; fs = fi - b.get("travel", 13)
        if f < fs or f > b["out"] + 12: continue
        srcs = [b["from"]] if isinstance(b["from"][0], str) else b["from"]
        for ((items, rng_), has_rules, ld), ln in zip(sb.T_LINES[b["id"]], b["lines"]):
            draw_text(fr, items, fi + ld, b["out"], exit_dir=b.get("exit", 1))
            if has_rules and "rule_span" in ln:
                p_ = sb.prog(f, fi + ld, fi + ld + 10, sb.eout) * (1 - sb.prog(f, b["out"], b["out"] + 8))
                if p_ > 0:
                    yy = ln["rule_y"]; gap_ = 14 * K
                    for xs_, xe_ in ((rng_[0] - gap_, ln["rule_span"][0]), (rng_[1] + gap_, ln["rule_span"][1])):
                        cv2.line(fr, (int(xs_), yy), (int(xs_ + (xe_ - xs_) * p_), yy), (255 * p_,) * 3, max(1, int(round(K))), cv2.LINE_AA)
    for (fa, fb, inten) in C.get("flashes", []):
        if fa <= f <= fb: q = math.sin(math.pi * (f - fa) / (fb - fa)) * inten; fr = fr * (1 - q) + sb.FLASH * q
    bx = C["ball"]
    if bx[0] <= f <= bx[1] + 14:   # the team network becomes the KV ball (Seedance ball plate)
        put(BALL, 0.8 + (f - bx[0]) * 0.1, np.float32([[1, 0, 0], [0, 1, 0]]), 0.85 * (1 - sb.prog(f, bx[1] - 6, bx[1])))
    return np.clip(sb.fill_bands((screen(np.clip(fr, 0, 255), PL) + sb.glow(L)) * gain * sb.VIS), 0, 255)

if only:
    import os as _os
    for f in only:
        if _os.environ.get("SB_DUMP"): Image.fromarray(render(f).astype(np.uint8)).save(f"{_os.environ['SB_DUMP']}_{f:03d}.png")
        else: Image.fromarray(sb.strip(render(f).astype(np.uint8), f)).save(f"{OUT}/frames/_f{f:03d}.jpg", quality=88)
    sys.exit(0)
OUT_FPS = C.get("out_fps", 30)
def pipe30(path, w, h):
    if K != 1:   # 4K master: the 3840x712 canvas (2 x 1920x356) -> the screen's 3840x708, high-quality H.264
        return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(OUT_FPS), "-i", "-",
                                 "-vf", "scale=" + os.environ.get("SB_OUT", "3840:708") + ":flags=lanczos", "-c:v", "libx264", "-preset", "slow"] + (["-b:v", os.environ["SB_BITRATE"], "-maxrate", os.environ["SB_BITRATE"], "-bufsize", "40M"] if os.environ.get("SB_BITRATE") else ["-crf", "12"]) + ["-profile:v", "high", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(OUT_FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
TAG = "" if K == 1 else "_" + os.environ.get("SB_OUT", "3840:708").replace(":", "x")
pc = pipe30(f"{OUT}/_clean_noaudio{TAG}.mp4", W, H); pa = pipe30(f"{OUT}/_annot_noaudio.mp4", W, H + 112) if K == 1 else None
for i in range(int(N / FPS * OUT_FPS)):
    f = i * FPS / OUT_FPS
    img = render(f).astype(np.uint8); pc.stdin.write(img.tobytes())
    if pa: pa.stdin.write(sb.strip(img, int(f)).tobytes())
    if i % 180 == 0: print("frame", i, flush=True)
for p in (pc, pa):
    if p: p.stdin.close(); p.wait()
print("video done")
