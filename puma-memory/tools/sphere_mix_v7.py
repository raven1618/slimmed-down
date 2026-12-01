"""Dec 1: scene restored (78.4 s). VO: "presente en más de 40 países" replaced by silence (not cut) so everything stays in sync.
Opening pulses (0.4 s + 1.05 k, peaks +0.42 s) get one heartbeat each (lub on the peak); epic kicks in when the ball appears (7.4 s, its 23.77 hit on 7.4)."""
import numpy as np, subprocess
from scipy.io import wavfile
SR = 48000; db = lambda x: 10 ** (x / 20); NO = int(78.4 * SR)
def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
v = load("vo_esfera/v2/audio_esfera.m4a"); v = np.pad(v, ((0, max(0, NO - len(v))), (0, 0)))[:NO]
a0, a1, x = int(15.20 * SR), int(17.95 * SR), int(0.01 * SR)
v[a0 - x:a0] *= np.linspace(1, 0, x)[:, None]; v[a0:a1] = 0; v[a1:a1 + x] *= np.linspace(0, 1, x)[:, None]
st = np.zeros((NO, 2), np.float32)
hb = load("hb_in/Heartbeat_(Loop).wav"); beat = hb[int(0.20 * SR):int(1.00 * SR)].copy()          # one lub-dub (lub at 0.255 s of the file)
f = int(0.05 * SR); beat[:f] *= np.linspace(0, 1, f)[:, None]; beat[-f:] *= np.linspace(1, 0, f)[:, None]
L = 0.255 - 0.20
for k in range(5):                                                   # the opening's 5 pulses
    s = int((0.4 + 1.05 * k + 0.42 - L) * SR); st[s:s + len(beat)] += beat * 0.6
epi = load("sphere_audio/epic.wav"); BALL = 7.4; E0 = 23.77 - 0.27; AT = BALL - 0.27
e = epi[int(E0 * SR):int(E0 * SR) + NO - int(AT * SR)].copy(); n = int(0.15 * SR)
e[:n] *= np.linspace(0, 1, n)[:, None]; e[-3 * SR:] *= (np.sin(np.linspace(np.pi / 2, 0, 3 * SR)) ** 2)[:, None]
e *= db(-1) / np.abs(e).max(); st[int(AT * SR):int(AT * SR) + len(e)] += e
hop = 960; r = np.sqrt(np.mean(v[:NO // hop * hop].reshape(-1, hop, 2) ** 2, axis=(1, 2))); act = (20 * np.log10(r + 1e-9) > -45).astype(float)
g = act.copy()
for i in range(len(g)):
    if act[i] == 0 and act[i:i + 20].any() and act[max(0, i - 20):i].any(): g[i] = 1
env = np.zeros_like(g); a_, rl = 1 - np.exp(-1 / 7.5), 1 - np.exp(-1 / 30)
for i in range(1, len(g)): env[i] = env[i - 1] + (a_ if g[i] > env[i - 1] else rl) * (g[i] - env[i - 1])
env = np.interp(np.arange(NO) / hop, np.arange(len(env)), env)
mix = st * (db(-7) * db(-3 * env))[:, None] + v; mix *= db(-1) / np.abs(mix).max()
wavfile.write("sphere_audio/v3/Esfera_mezcla_v7.wav", SR, (mix * 2147483647).astype(np.int32)); print("ok", len(mix) / SR)
