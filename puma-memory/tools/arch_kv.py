"""Client Nov 30 (Benjamín): event KV video adapted to the semicircular DJ screen (LED 700 x 350 cm, 78 modules).
Seamless loop: the KV ball (same code as the sphere: green panels, neon seams) seen from the front, PUMA KV lockup on top.
Canvas 2:1, semicircle die-cut (black outside)."""
import sys, math
sys.argv = ["x", "0.5"]; sys.path.insert(0, "/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/tools")
import numpy as np, cv2, subprocess
import sphere_render as SR, close_swap as CS
W, H = int(sys.argv_w) if False else 1920, 960; FPS = 30; LOOP = 10.0; NF = int(LOOP * FPS)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
cx, cy, RS = W / 2, H * 0.60, H * 1.10                    # the ball seen from the front (orthographic), its front pentagon behind the lockup (client ref)
X = (xx - cx) / RS; Y = -(yy - cy) / RS; Z = np.sqrt(np.clip(1 - X ** 2 - Y ** 2, 0, 1))
D = np.stack([X, Y, Z], -1).astype(np.float32)
r = np.hypot(xx - W / 2, yy - H); MASK = np.clip((H - r) / 2.0, 0, 1)[..., None]          # semicircle, base on the bottom edge
kv, ka = CS._kv_lockup(int(H * 0.44)); kh, kw = ka.shape; KX, KY = int(W / 2 - kw / 2), int(H * 0.575 - kh / 2)
def field(Dd, Rm):                                     # = SR.ball_field_dirs, for this canvas size
    Q = Dd.reshape(-1, 3) @ Rm.T; s_ = Q @ SR.NF.T
    idx = np.argpartition(-s_, 1, axis=1)[:, :2]
    s1 = np.take_along_axis(s_, idx[:, :1], 1)[:, 0]; s2 = np.take_along_axis(s_, idx[:, 1:2], 1)[:, 0]
    a, b = np.maximum(s1, s2), np.minimum(s1, s2)
    return (a - b).reshape(H, W), a.reshape(H, W), Q.reshape(H, W, 3)
def ball(t):
    Rb = SR.RZ_UP @ SR.roty(0.06 * math.sin(2 * math.pi * t / LOOP))            # slow sway, returns to the start (loop)
    d, cent, Q = field(D, Rb)
    breath = 0.85 + 0.15 * math.sin(2 * math.pi * t / 2.5)                      # 4 breaths per loop
    L = SR.neon(d, SR.SW, breath, Q=Q, t=t)
    g = cv2.GaussianBlur(L, (0, 0), 6) * 0.6 + cv2.GaussianBlur(L, (0, 0), 18) * 0.4
    return SR.green_fill(cent, Q) * 0.85 + L + g * 0.6
def frame(i):
    t = i / FPS; fr = ball(t)
    if t > LOOP - 0.6:                                   # neon strands' own drift: blend into the loop start
        w = SR.ease((t - (LOOP - 0.6)) / 0.6); fr = fr * (1 - w) + ball(t - LOOP) * w
    # soft dark scrim behind the lockup so the type reads; the light never touches the text
    sc = np.exp(-(((xx - W / 2) / (kw * 0.62)) ** 2 + ((yy - (KY + kh / 2)) / (kh * 0.75)) ** 2) ** 1.5)[..., None] * 0.55
    fr = fr * (1 - sc)
    a = ka[..., None]; fr[KY:KY + kh, KX:KX + kw] = fr[KY:KY + kh, KX:KX + kw] * (1 - a) + kv * a
    return np.clip(fr * MASK, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    out = sys.argv_out if False else "/home/user/slimmed-down/review_nov30/KV_pantalla_semicircular_1920x960_loop10s.mp4"
    if len(sys.argv) > 1 and "--test" in sys.argv: pass
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
    a, b, c = frame(0).astype(int), frame(NF - 1).astype(int), frame(1).astype(int)
    print("done", NF, "seam", round(float(np.abs(a - b).mean()), 2), "step", round(float(np.abs(c - a).mean()), 2))
    cv2.imwrite("/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/qc/arch_f0.png", cv2.cvtColor(frame(0), cv2.COLOR_RGB2BGR))
