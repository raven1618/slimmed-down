# Section 2 content textures: R1 archive card (keyed on green -> widened -> animated -> unkeyed -> cropped to the teaser slot)
import numpy as np, cv2, os
W, H = 1400, 600
GREEN = np.array([0, 177, 64], np.float32)
POLY = np.array([(0, 0), (322, 0), (332, 8), (362, 22), (404, 70), (410, 98), (456, 122), (258, 336), (0, 336)], np.float32)  # slot, 1824x336 coords
def ss(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def src(i):
    rgb = cv2.resize(cv2.imread(f"r1/r{i:03d}.png"), (W, H), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32)
    a = cv2.resize(cv2.imread(f"r1m/r{i:03d}.png", 0), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    return rgb, a
polymask = np.zeros((H, W), np.uint8); cv2.fillPoly(polymask, [np.round(POLY * (W / 783.0)).astype(np.int32)], 255)
polymask = cv2.GaussianBlur(polymask, (3, 3), 0).astype(np.float32) / 255
def frame_idx(f):
    if f < 42: return 1
    return int(round(1 + min(1, (f - 42) / 26) * 44))
A45 = np.load("A45.npy"); I2 = np.float32([[1, 0, 0], [0, 1, 0]])
MASTER = cv2.resize(cv2.imread("ls_5s.png")[:, :1566], (W, H), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32)
def card(f):
    rgb, a = src(frame_idx(f)); keyed = rgb * a + GREEN * (1 - a)
    xs = np.arange(W, dtype=np.float32)[None, :, None] / W
    if f < 10: k = np.zeros_like(xs)
    elif f < 28: s = ss((f - 10) / 18) * 1.04 - 0.02; k = (xs < s).astype(np.float32)
    elif f < 70: k = np.ones_like(xs)
    else: k = np.full_like(xs, 1 - ss((f - 68) / 5))
    out = keyed * k + rgb * (1 - k)
    if f >= 72:  # crop: reframe to the teaser's framing, then hand over to the master's own slot pixels
        t = ss((f - 72) / 8); M = (I2 * (1 - t) + A45 * t).astype(np.float32)
        out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        c = ss((f - 78) / 6); out = out * (1 - c) + MASTER * c
    if 10 <= f < 28:  # scan line with soft glow
        d = np.abs(xs - s) * W; out = out + (255 - out) * np.clip(np.exp(-(d / 2.0) ** 2) + 0.35 * np.exp(-(d / 14.0) ** 2), 0, 1)
    alpha = np.ones((H, W), np.float32)
    if f >= 73: alpha = polymask + (1 - polymask) * (1 - ss((f - 73) / 7))
    return np.dstack([np.clip(out, 0, 255), alpha * 255]).astype(np.uint8)
os.makedirs("card", exist_ok=True)
for f in range(1, 101): cv2.imwrite(f"card/c{f:04d}.png", cv2.cvtColor(card(f), cv2.COLOR_RGBA2BGRA))
# long screen: placeholder (slot dimmed + dashed outline) and landed state (final card frame composited into the slot)
ls = cv2.imread("ls_5s.png")[:, :, ::-1].astype(np.float32); LH, LW = ls.shape[:2]; sc = LW / 1824.0
pm = np.zeros((LH, LW), np.uint8); cv2.fillPoly(pm, [np.round(POLY * sc).astype(np.int32)], 255); pmf = pm.astype(np.float32)[..., None] / 255
rgb, _ = src(45); slot = cv2.resize(rgb, (int(round(783 * sc)), LH), interpolation=cv2.INTER_AREA)
landed = ls.copy(); landed[:, :slot.shape[1]] = slot * pmf[:, :slot.shape[1]] + ls[:, :slot.shape[1]] * (1 - pmf[:, :slot.shape[1]])
ph = ls * (1 - pmf) + np.array([14, 30, 22], np.float32) * pmf
ph = ph.astype(np.uint8).copy(); pts = np.round(POLY * sc).astype(np.int32)
for i in range(len(pts)):
    p0, p1 = pts[i].astype(float), pts[(i + 1) % len(pts)].astype(float); L = np.linalg.norm(p1 - p0); n = int(L // 18)
    for j in range(0, n, 2): cv2.line(ph, tuple((p0 + (p1 - p0) * j / max(n, 1)).astype(int)), tuple((p0 + (p1 - p0) * min(j + 1, n) / max(n, 1)).astype(int)), (255, 255, 255), 3, cv2.LINE_AA)
cv2.imwrite("ls_placeholder.png", ph[:, :, ::-1]); cv2.imwrite("ls_landed.png", cv2.imread("ls_5s.png")); print("ok")
