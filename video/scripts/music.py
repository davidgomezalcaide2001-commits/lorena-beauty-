"""Genera public/musica.wav: vals de guitarra (100 ppm) + oleaje. Pieza original.
Uso: pip install numpy scipy; python3 scripts/music.py; npx remotion ffmpeg -i public/musica.wav -b:a 192k public/musica.mp3"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR, BAR, BARS = 44100, 1.8, 13
N = int(SR * BAR * BARS)
rng = np.random.default_rng(24)
mix = np.zeros((N + SR * 4, 2))


def pluck(midi, dur, vel):
    f = 440 * 2 ** ((midi - 69) / 12)
    n, p = int(SR * dur), SR / f
    # Suma de armónicos con caída propia: timbre de cuerda de nailon, siempre afinado
    t = np.arange(n) / SR
    out = np.zeros(n)
    for h in range(1, 14):
        if f * h > 9000:
            break
        amp = abs(np.sin(np.pi * h * 0.22)) / h ** 1.25
        out += amp * np.sin(2 * np.pi * f * h * t + rng.random()) * np.exp(-t * (1.5 + 0.9 * h) * (f / 220) ** 0.4)
    click = rng.normal(size=n) * np.exp(-t * 350) * 0.05
    out = (out + click) * np.minimum(1, t / 0.003) * np.minimum(1, (dur - t) / 0.08)
    return out * vel


def add(sig, at, pan=0.0):
    i = int(at * SR)
    sig = sig[: len(mix) - i]
    mix[i : i + len(sig), 0] += sig * np.cos((pan + 1) * np.pi / 4)
    mix[i : i + len(sig), 1] += sig * np.sin((pan + 1) * np.pi / 4)


# bajo + 5 notas de arpegio, y melodía (tiempo en pulsos, nota)
chords = [
    (45, [57, 60, 64, 60, 57]), (38, [57, 62, 65, 62, 57]),
    (41, [57, 60, 65, 60, 57]), (36, [55, 60, 64, 60, 55]),
    (41, [57, 60, 65, 60, 57]), (43, [55, 59, 62, 59, 55]),
    (45, [57, 60, 64, 60, 57]), (36, [55, 60, 64, 60, 55]),
    (38, [57, 62, 65, 62, 57]), (43, [55, 59, 65, 59, 55]),
    (41, [57, 60, 65, 60, 57]), (43, [55, 59, 62, 59, 55]),
]
melody = [
    [], [], [(0, 72), (2, 74)], [(0, 76), (2, 79)], [(0, 77), (1, 76), (2, 72)], [(0, 74), (2, 71)],
    [(0, 72), (1, 74), (2, 76)], [(0, 79)], [(0, 77), (1, 76), (2, 74)], [(0, 74), (2, 79)],
    [(0, 81), (2, 79)], [(0, 79), (1, 77), (2, 74)],
]
for b, (bass, arp) in enumerate(chords):
    t0, v = b * BAR, 0.75 if b < 2 else 1.0
    add(pluck(bass, 1.9, 0.6 * v), t0, -0.1)
    for k, m in enumerate(arp):
        add(pluck(m, 1.3, (0.24 + 0.04 * rng.random()) * v), t0 + (k + 1) * BAR / 6 + rng.normal() * 0.004, -0.35)
    for beat, m in melody[b]:
        add(pluck(m, 1.9, 0.42), t0 + beat * BAR / 3, 0.3)
for k, m in enumerate([36, 48, 55, 60, 64, 72]):
    add(pluck(m, 3.5, 0.42), 12 * BAR + k * 0.035, -0.2 + k * 0.08)

ir_t = np.arange(int(SR * 1.6)) / SR
wet = np.stack([fftconvolve(mix[:, c], rng.normal(size=len(ir_t)) * np.exp(-ir_t * 4.2))[: len(mix)] for c in (0, 1)], 1)
mix += wet * 0.012

# Oleaje: fondo suave y una ola en cada cambio de escena
t = np.arange(len(mix)) / SR
env = np.full(len(mix), 0.1)
for at, g in [(0, .35), (2, 1), (4, .4), (5, .4), (6, .4), (7, .4), (8, .5), (10, .9)]:
    d = t - at * BAR
    env += g * np.where(d < 0, np.exp(d * 4.5), np.exp(-d * 1.5))
for c in (0, 1):
    n = sosfilt(butter(2, [250, 3800], "band", fs=SR, output="sos"), rng.normal(size=len(mix)))
    mix[:, c] += n * env * 0.16

mix = mix[:N] / np.abs(mix[:N]).max()
mix = np.tanh(mix * 1.5) / np.tanh(1.5) * 0.85
mix[-int(SR * 0.9):] *= np.linspace(1, 0, int(SR * 0.9))[:, None]
wavfile.write("public/musica.wav", SR, (mix * 32767).astype(np.int16))
