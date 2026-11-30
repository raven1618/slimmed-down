"""Client Nov 30: cut "presente en más de 40 países" from the sphere VO (with the +40 card). 2.6 s removed from video and VO (VO stays in sync after the cut).
VO: [15.20, 17.95] removed (end of "global" -> silence before "por eso"), 0.15 s of silence put back = 2.60 s net. Music: epic only, same alignment (hit 6.0 s)."""
import numpy as np, subprocess
from scipy.io import wavfile
SR = 48000; db = lambda x: 10 ** (x / 20); NO = int(75.8 * SR)
def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
v = load("vo_esfera/v2/audio_esfera.m4a"); a0, a1 = int(15.20 * SR), int(17.95 * SR); x = int(0.01 * SR)
head = v[:a0].copy(); tail = v[a1:].copy()
head[-x:] *= np.linspace(1, 0, x)[:, None]; tail[:x] *= np.linspace(0, 1, x)[:, None]
v = np.concatenate([head, np.zeros((int(0.15 * SR), 2), np.float32), tail]); v = np.pad(v, ((0, max(0, NO - len(v))), (0, 0)))[:NO]
epi = load("sphere_audio/epic.wav"); E0 = 23.77 - 6.0
st = epi[int(E0 * SR):int(E0 * SR) + NO].copy(); n = int(0.3 * SR)
st[:n] *= (np.sin(np.linspace(0, np.pi / 2, n)) ** 2)[:, None]; st[-3 * SR:] *= (np.sin(np.linspace(np.pi / 2, 0, 3 * SR)) ** 2)[:, None]
hop = 960; r = np.sqrt(np.mean(v[:NO // hop * hop].reshape(-1, hop, 2) ** 2, axis=(1, 2))); act = (20 * np.log10(r + 1e-9) > -45).astype(float)
g = act.copy()
for i in range(len(g)):
    if act[i] == 0 and act[i:i + 20].any() and act[max(0, i - 20):i].any(): g[i] = 1
env = np.zeros_like(g); a_, rl = 1 - np.exp(-1 / 7.5), 1 - np.exp(-1 / 30)
for i in range(1, len(g)): env[i] = env[i - 1] + (a_ if g[i] > env[i - 1] else rl) * (g[i] - env[i - 1])
env = np.interp(np.arange(NO) / hop, np.arange(len(env)), env)
st *= db(-1) / np.abs(st).max(); mix = st * (db(-7) * db(-3 * env))[:, None] + v; mix *= db(-1) / np.abs(mix).max()
wavfile.write("sphere_audio/v3/Esfera_mezcla_v6_sin40.wav", SR, (mix * 2147483647).astype(np.int32))
wavfile.write("qc/_vo_sin40.wav", SR, (v * 2147483647).astype(np.int32)); print("ok", len(mix) / SR)
