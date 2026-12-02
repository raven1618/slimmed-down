"""Client Nov 30: the semicircular DJ screen plays the client's neon player sequence (4K original, dl_vid/cierre_orig.mp4) - "así como este nomás".
16:9 -> 2:1 semicircle (black outside), crop kept on the action; 0.5 s end->start blend so it loops."""
import numpy as np, cv2, subprocess, sys
SRC = "/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/dl_vid/cierre_orig.mp4"
W = int(sys.argv[1]) if len(sys.argv) > 1 else 1920; H = W // 2; OUT = sys.argv[2]
r = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"scale={W}:-2:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
fh = round(W * 2160 / 3840 / 2) * 2; F = np.frombuffer(r, np.uint8).reshape(-1, fh, W, 3)
y0 = int((fh - H) * 0.9)                                   # keep the ground line and the ball; drop the top of the thighs
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
M = np.clip((H - np.hypot(xx - W / 2, yy - H)) / (W / 1920), 0, 1)[..., None]
import os
if os.environ.get("NOMASK") == "1": M = np.ones_like(M)   # Dec 2: physical arch frame does the masking (client's method); full canvas
# client Nov 30: "al final cuando se agranda la pelota meter ahí el logo del evento centrado… así como ese inicio" -> KV lockup in the big pentagon,
# held 2 s on the last frame, then the loop blends back to the start
sys.path.insert(0, "/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/tools"); import close_swap as CS
kv, ka = CS._kv_lockup(int(H * 0.44)); kh, kw = ka.shape; YT = H * 0.52; KX, KY = int(W / 2 - kw / 2), int(YT - kh / 2)
LOGO_IN, HOLD, XF = 5.2, 60, 15
seq = list(range(len(F))) + [len(F) - 1] * HOLD; n = len(seq) - XF
def put_logo(f, j):
    tt = j / 30; a = min(max((tt - LOGO_IN) / 0.4, 0), 1); a = a * a * (3 - 2 * a)
    if a <= 0: return f
    sc = np.exp(-(((xx - W / 2) / (kw * 0.62)) ** 2 + ((yy - (KY + kh / 2)) / (kh * 0.75)) ** 2) ** 1.5)[..., None] * 0.5 * a
    f = f * (1 - sc); al = ka[..., None] * a
    f[KY:KY + kh, KX:KX + kw] = f[KY:KY + kh, KX:KX + kw] * (1 - al) + kv * al; return f
PCX, PCY = 906 * W / 1920, 526 * W / 1920                 # measured centre of the close-up pentagon (full frame), steady from 5.1 s
ZS = 1.06
def get(j):                                                   # client: logo centred -> the pentagon is moved to the centre (eased push-in), logo on it
    tt = j / 30; q = min(max((tt - 4.8) / 0.6, 0), 1); q = q * q * (3 - 2 * q)
    s = 1 + (ZS - 1) * q; tx = (1 - q) * 0 + q * (W / 2 - s * PCX); ty = q * (YT + y0 - s * PCY)
    M = np.float32([[s, 0, tx], [0, s, ty]]) if q > 0 else None
    f = F[seq[j]] if M is None else cv2.warpAffine(F[seq[j]], M, (W, fh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return put_logo(f[y0:y0 + H].astype(np.float32), j)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                      "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(n):
    f = get(i)
    if i < XF: w = (i + 0.5) / XF; f = get(n + i) * (1 - w) + f * w
    p.stdin.write(np.clip(f * M, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print("frames", n, "y0", y0)
