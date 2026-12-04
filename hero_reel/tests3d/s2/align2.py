import cv2, numpy as np
R = "/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/roque_haedo/"
W, H = 1400, 600; GREEN = (64, 177, 0)  # BGR
def sift_A(src, dst, mask_src=None):
    s = cv2.SIFT_create(6000); k1, d1 = s.detectAndCompute(cv2.cvtColor(src, 6), mask_src); k2, d2 = s.detectAndCompute(cv2.cvtColor(dst, 6), None)
    g = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < 0.75 * b.distance]
    A, inl = cv2.estimateAffinePartial2D(np.float32([k1[a.queryIdx].pt for a in g]), np.float32([k2[a.trainIdx].pt for a in g]), method=cv2.RANSAC, ransacReprojThreshold=3)
    return A, int(inl.sum()), len(g)
G = cv2.resize(cv2.imread(R + "close/roque_green.png"), (W, H), interpolation=cv2.INTER_AREA)
st = cv2.imread(R + "upload/R4_Roque_Paraguay24.png"); sw = int(round(H * st.shape[1] / st.shape[0]))
S_c = np.full((H, W, 3), 255, np.uint8); S_c[:, (W - sw) // 2:(W - sw) // 2 + sw] = cv2.resize(st, (sw, H), interpolation=cv2.INTER_AREA)
cv2.imwrite("S_canvas.png", S_c); print("still width", sw, sw / H)
A_gs, n, m = sift_A(G, S_c); print("green->still", np.round(A_gs, 3).tolist(), n, m)
def onG(p):
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED); a = im[:, :, 3:4].astype(np.float32) / 255
    return (im[:, :, :3] * a + np.array(GREEN) * (1 - a)).astype(np.uint8), im
L0, _ = onG(R + "anim_roque/L/000.png"); A_lg, n, m = sift_A(L0, G); print("L->green", np.round(A_lg, 3).tolist(), n, m)
ls = cv2.imread("ls_27s.png"); slot = cv2.resize(ls[:, :1566], (W, H), interpolation=cv2.INTER_AREA)
L29, _ = onG(R + "anim_roque/L/029.png"); L29c = cv2.warpAffine(L29, A_lg, (W, H), borderValue=GREEN)
A_cm, n, m = sift_A(L29c, slot); print("canvas->master", np.round(A_cm, 3).tolist(), n, m)
np.savez("align2.npz", A_gs=A_gs, A_lg=A_lg, A_cm=A_cm, sw=sw)
chk = np.vstack([cv2.addWeighted(cv2.warpAffine(G, A_gs, (W, H)), 0.5, S_c, 0.5, 0), cv2.addWeighted(cv2.warpAffine(L29c, A_cm, (W, H)), 0.5, slot, 0.5, 0)])
cv2.imwrite("align2_chk.jpg", cv2.resize(chk, (700, 600)))
