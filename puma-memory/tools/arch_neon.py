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
XF = 15; n = len(F) - XF
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                      "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(n):
    f = F[i, y0:y0 + H].astype(np.float32)
    if i < XF: w = (i + 0.5) / XF; f = F[n + i, y0:y0 + H].astype(np.float32) * (1 - w) + f * w
    p.stdin.write(np.clip(f * M, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print("frames", n, "y0", y0)
