"""Synthesize the 48s story-shaped beat bed (112 BPM) for the SignFlow demo.

Usage: python make_music.py media/music.wav  (needs numpy)"""
import sys, wave
import numpy as np

SR = 48000
DUR = 48.0
BPM = 112.0
BEAT = 60.0 / BPM
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)

# Story sections (seconds), matched to narration
T_STAKES, T_QUIET, T_DROP, T_PAYOFF, T_CTA, T_END = 4.13, 16.07, 17.52, 36.57, 43.47, 48.0


def note(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def add(sig, t0, pan=0.0, gain=1.0):
    i = int(t0 * SR)
    if i >= N:
        return
    sig = sig[: N - i] * gain
    L[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 - pan))
    R[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 + pan))


def env(n, a=0.005, d=0.2, sustain=0.0, rel=0.05):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * (sustain + (1 - sustain) * np.exp(-t / d))
    tail = int(rel * SR)
    if tail and n > tail:
        e[-tail:] *= np.linspace(1, 0, tail)
    return e


def kick(gain=1.0):
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * gain


def hat(gain=1.0, decay=0.035):
    n = int(0.12 * SR)
    x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))  # crude highpass
    return x * np.exp(-np.arange(n) / SR / decay) * 0.25 * gain


def clap(gain=1.0):
    n = int(0.25 * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    e = sum(np.exp(-np.maximum(0, t - o) * 60) * (t >= o) for o in (0, 0.011, 0.022)) + 0.6 * np.exp(-t * 14)
    return np.diff(np.concatenate([[0], x])) * e * 0.18 * gain


def tick(gain=1.0):
    n = int(0.03 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 300) * 0.35 * gain


def bass(midi, dur, gain=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = note(midi)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sign(np.sin(2 * np.pi * f * t))
    return x * env(n, 0.004, dur * 0.8, 0.3, 0.03) * 0.32 * gain


def pluck(midi, dur, gain=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = note(midi)
    x = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.4 for k in range(1, 6))
    return x * env(n, 0.002, 0.16, 0.0, 0.02) * 0.16 * gain


def pad(midis, dur, gain=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for m in midis:
        for det in (-0.12, 0.0, 0.12):
            f = note(m + det)
            x += np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    a = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.6)
    return x * a * 0.035 * gain


def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    sweep = np.sin(2 * np.pi * np.cumsum(300 + 2500 * (t / dur) ** 2) / SR)
    return (x * 0.05 + sweep * 0.06) * (t / dur) ** 2.5


# Chords as (root midi for bass, chord tones)
MINOR = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]   # Am F C G
MAJOR = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [57, 60, 64]), (41, [57, 60, 65])]   # C G Am F

# 1) Hook: clock ticks on every beat with a soft sub pulse
t = 0.0
while t < T_STAKES - 0.05:
    add(tick(1.0 if int(round(t / BEAT)) % 2 == 0 else 0.6), t, pan=0.3)
    t += BEAT / 2 if t > 2.0 else BEAT
add(pad([45, 52, 57], T_STAKES + 0.4, 0.8), 0.0)
add(kick(0.9), 1.84)  # "six"

# 2) Stakes groove: four-on-the-floor, offbeat hats, minor bass 8ths
bar = 4 * BEAT
b = 0
t = T_STAKES
while t < T_QUIET - 0.05:
    root, tones = MINOR[b % 4]
    for k in range(4):
        tb = t + k * BEAT
        if tb >= T_QUIET - 0.05:
            break
        add(kick(0.8), tb)
        add(hat(0.8), tb + BEAT / 2, pan=0.35)
        for e8 in range(2):
            add(bass(root if e8 == 0 else root + 12, BEAT / 2 * 0.95, 0.9), tb + e8 * BEAT / 2)
    add(pad(tones, min(bar, T_QUIET - t), 1.0), t)
    b += 1
    t += bar

# 3) Quiet: almost nothing, a riser into the reveal
add(pad([57, 64], T_DROP - T_QUIET, 0.5), T_QUIET)
add(riser(T_DROP - T_QUIET), T_QUIET)

# 4) Reveal + product: bright major, claps on 2 and 4, pluck arps
b = 0
t = T_DROP
add(kick(1.2), T_DROP)
while t < T_END - 0.05:
    root, tones = MAJOR[b % 4]
    section_gain = 1.15 if T_PAYOFF <= t < T_CTA else 1.0
    for k in range(4):
        tb = t + k * BEAT
        if tb >= T_END - 1.2:
            break
        add(kick(0.85 * section_gain), tb)
        add(hat(0.7, 0.03), tb + BEAT / 2, pan=0.35)
        add(hat(0.35, 0.02), tb + BEAT / 4, pan=-0.3)
        if k in (1, 3):
            add(clap(section_gain), tb, pan=-0.1)
        for e8 in range(2):
            add(bass(root if e8 == 0 else root + 12, BEAT / 2 * 0.95, section_gain), tb + e8 * BEAT / 2)
        arp = tones + [tones[0] + 12]
        for s in range(4):
            add(pluck(arp[(k * 4 + s) % 4] + 12, BEAT / 4 * 1.5, 0.9 * section_gain), tb + s * BEAT / 4, pan=0.5 if s % 2 else -0.5)
    add(pad(tones, min(bar, T_END - t), 1.2 * section_gain), t)
    b += 1
    t += bar

# 5) Final hit on "Start" and ring out
add(kick(1.2), 45.2)
add(pad([48, 55, 60, 64, 67], 2.8, 1.6), 45.2)

mix = np.stack([L, R], axis=1)
# gentle bus compression-ish saturation, then normalize
mix = np.tanh(mix * 1.6) / 1.6
fade = int(1.2 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.89
pcm = (mix * 32767).astype("<i2")
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("wrote", sys.argv[1])
