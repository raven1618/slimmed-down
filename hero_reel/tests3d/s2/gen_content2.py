# Section 2 v2 content, from the job's own assets: R4 still -> roque_green (format on green) -> anim_roque/L (animated key) -> keyed out, reframed, cropped -> teaser at 27 s
import numpy as np, cv2, os
R = "/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/roque_haedo/"
W, H = 1400, 600; GRN = np.array([0, 177, 64], np.float32)
POLY = np.array([(0, 0), (322, 0), (332, 8), (362, 22), (404, 70), (410, 98), (456, 122), (258, 336), (0, 336)], np.float32)
al = np.load("align2.npz"); A_lg, A_cm = al["A_lg"], al["A_cm"]; I2 = np.float32([[1, 0, 0], [0, 1, 0]])
def ss(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
S_c = cv2.imread("S_canvas.png")[:, :, ::-1].astype(np.float32)
G = cv2.resize(cv2.imread(R + "close/roque_green.png"), (W, H), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32)
def Lf(i):
    im = cv2.imread(R + f"anim_roque/L/{i:03d}.png", cv2.IMREAD_UNCHANGED).astype(np.float32)
    im = cv2.warpAffine(im, A_lg, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    return im[:, :, 2::-1], im[:, :, 3:4] / 255
wm = cv2.imread("wing_mask.png", 0); cs, _ = cv2.findContours(wm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
WING = max(cs, key=cv2.contourArea); wm = np.zeros_like(wm); cv2.drawContours(wm, [WING], -1, 255, -1)   # wing slot (left of the black lines), holes filled
pm = cv2.GaussianBlur(wm, (3, 3), 0).astype(np.float32)[..., None] / 255
os.makedirs("card2", exist_ok=True)
for f in range(1, 101):
    xs = np.arange(W, dtype=np.float32)[None, :, None] / W; alpha = np.ones((H, W, 1), np.float32)
    if f < 10: out = S_c
    elif f < 24:
        s = ss((f - 10) / 14) * 1.04 - 0.02; k = (xs < s).astype(np.float32); out = G * k + S_c * (1 - k)
        d = np.abs(xs - s) * W; out = out + (255 - out) * np.clip(np.exp(-(d / 2.0) ** 2) + 0.35 * np.exp(-(d / 14.0) ** 2), 0, 1)
    elif f < 40: out = G
    else:
        rgb, a = Lf(int(round(min(1, (f - 40) / 28) * 29)))
        out = rgb * a + GRN * (1 - a)
        if f >= 66:                                              # key out: the green drops away, only the player stays
            k = ss((f - 66) / 6); alpha = a + (1 - a) * (1 - k); out = rgb * a + GRN * (1 - a) * (1 - k) + rgb * 0  # colour where alpha survives
            out = np.where(a > 0.02, rgb, GRN)
        if f >= 70:                                              # reframe to his place in the teaser, then crop by the wing diagonal
            t = ss((f - 70) / 10); M = (I2 * (1 - t) + A_cm * t).astype(np.float32)
            out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            alpha = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)[..., None]
        if f >= 76: alpha = alpha * (pm + (1 - pm) * (1 - ss((f - 76) / 6)))
    cv2.imwrite(f"card2/c{f:04d}.png", np.dstack([np.clip(out, 0, 255)[:, :, ::-1], np.clip(alpha * 255, 0, 255)]).astype(np.uint8))
# long screen (4K master with the black lines, 27 s): empty wing slot with dashed outline -> landed = real teaser frame
ls = cv2.imread("ls4k_27s.png"); LH, LW = ls.shape[:2]; SW = int(al["SW"]); k = SW / W
big = cv2.resize(wm, (SW, LH), interpolation=cv2.INTER_NEAREST); m = np.zeros((LH, LW), np.uint8); m[:, :SW] = big
ph = ls.copy(); ph[m > 0] = (22, 30, 14)
cont = (WING[:, 0, :].astype(np.float32) * [k, LH / H]).astype(np.int32)
for i in range(0, len(cont) - 1, 24): cv2.line(ph, tuple(cont[i]), tuple(cont[min(i + 12, len(cont) - 1)]), (255, 255, 255), 3, cv2.LINE_AA)
cv2.imwrite("ls2_placeholder.png", ph); cv2.imwrite("ls2_landed.png", ls); print("ok", SW)
