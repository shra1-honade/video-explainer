"""Procedural motion-graphics sound effects and ambient synth score engine.
Synthesizes studio-clean motion cues (whooshes, sub-drops, risers, rumbles, chimes, pops, ticks)
and speech-pocketed ambient pads in pure NumPy at 48 kHz stereo with zero external assets or API keys."""
import hashlib, re
import numpy as np

SR = 48000

CHORD_BANKS = {
    "cosmic": [
        (73.42, 146.83, 220.00, 261.63, 329.63, 440.00),   # Dm9
        (58.27, 116.54, 174.61, 220.00, 293.66, 392.00),   # Bbmaj9(#11)
        (87.31, 174.61, 261.63, 329.63, 392.00, 523.25),   # Fmaj9
        (65.41, 130.81, 196.00, 246.94, 293.66, 392.00),   # Cmaj9
    ],
    "warm": [
        (87.31, 174.61, 220.00, 261.63, 392.00),           # Fmaj9
        (73.42, 146.83, 220.00, 261.63, 329.63),           # Dm9
        (58.27, 116.54, 174.61, 220.00, 293.66),           # Bbmaj7
        (65.41, 130.81, 196.00, 220.00, 329.63),           # C6/9
    ],
    "minimal": [
        (73.42, 146.83, 220.00, 329.63),                   # D5 add9
        (65.41, 130.81, 196.00, 293.66),                   # C5 add9
        (58.27, 116.54, 174.61, 261.63),                   # Bb5 add9
        (65.41, 130.81, 196.00, 293.66),                   # C5 add9
    ],
}


def _one_pole_lp(x, cutoff_hz, sr=SR):
    """Fast vectorized-chunk or recursive 1-pole low-pass filter; keeps speech band uncluttered."""
    rc = 1.0 / (2.0 * np.pi * max(20.0, float(cutoff_hz)))
    dt = 1.0 / sr
    alpha = dt / (rc + dt)
    # Use scipy-free fast IIR via block convolution approximation when long, exact loop when short.
    n = len(x)
    if n <= sr * 3:
        out = np.empty_like(x)
        y = 0.0
        for i in range(n):
            y += alpha * (x[i] - y)
            out[i] = y
        return out
    # Impulse response of 1-pole LP decays to < -90 dB within ~10 time constants
    ir_len = min(4096, max(32, int(10.0 / alpha)))
    k = np.arange(ir_len, dtype=np.float64)
    ir = alpha * ((1.0 - alpha) ** k)
    ir /= np.sum(ir)
    if x.ndim == 2:
        return np.column_stack([np.convolve(x[:, c], ir, mode="same") for c in range(x.shape[1])])
    return np.convolve(x, ir, mode="same")


def _stereo_pan(mono, pan=0.0):
    """Equal-power stereo panner (-1.0 left .. +1.0 right)."""
    p = float(np.clip(pan, -1.0, 1.0))
    angle = (p + 1.0) * (np.pi / 4.0)
    return np.column_stack([mono * np.cos(angle), mono * np.sin(angle)])


def _fade_edges(sig, attack_s=0.008, release_s=0.03, sr=SR):
    n = len(sig)
    na = min(n // 2, max(1, int(attack_s * sr)))
    nr = min(n // 2, max(1, int(release_s * sr)))
    env = np.ones(n, dtype=np.float64)
    env[:na] = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, na)))
    env[-nr:] = 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, nr)))
    return sig * env[:, None] if sig.ndim == 2 else sig * env


def _stereo_wash(stereo, sr=SR):
    """Lush stereo feedback delay wash (Haas + multi-tap) so pads and chimes sit wide around center speech."""
    n = len(stereo)
    out = stereo.copy()
    taps = ((0.113, 0.26, 0), (0.179, 0.22, 1), (0.293, 0.16, 1), (0.419, 0.12, 0))
    for delay_s, gain, swap in taps:
        d = int(delay_s * sr)
        if d < n:
            src = stereo[:-d, ::-1] if swap else stereo[:-d]
            out[d:] += src * gain
    return out


def synth_ambient_score(duration, mood="cosmic", sr=SR):
    """Generate a warm, slow-evolving stereo ambient synth bed pocketed below/around spoken voice."""
    n = max(1, int(round(duration * sr)))
    chords = CHORD_BANKS.get((mood or "cosmic").lower(), CHORD_BANKS["cosmic"])
    chord_dur = 8.5
    n_slots = max(1, int(np.ceil(duration / chord_dur)) + 1)
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    xfade = 2.4

    for slot in range(n_slots):
        t0 = slot * chord_dur - (xfade if slot > 0 else 0.0)
        t1 = (slot + 1) * chord_dur + xfade
        i0 = max(0, int(t0 * sr))
        i1 = min(n, int(t1 * sr))
        if i1 <= i0:
            continue
        m = i1 - i0
        t = np.arange(m, dtype=np.float64) / sr
        freqs = chords[slot % len(chords)]

        # Smooth raised-cosine crossfade envelope per chord
        env = np.ones(m, dtype=np.float64)
        fi = min(m // 2, int(xfade * sr)) if slot > 0 else min(m // 3, int(1.1 * sr))
        fo = min(m // 2, int(xfade * sr))
        if fi > 1:
            env[:fi] = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, fi)))
        if fo > 1:
            env[-fo:] = 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fo)))

        chord_l = np.zeros(m, dtype=np.float64)
        chord_r = np.zeros(m, dtype=np.float64)
        for idx, f in enumerate(freqs):
            # Weight bass/low-mid warmly; keep upper voices delicate so 1-3 kHz stays clear for speech
            weight = 0.42 if idx == 0 else (0.30 if idx == 1 else 0.16 / (1 + 0.32 * (idx - 2)))
            detune = 1.0022 if (idx % 2 == 0) else 0.9978
            ph_l = 0.7 * idx + 0.4 * slot
            ph_r = 1.9 * idx + 0.9 * slot
            lfo = 0.85 + 0.15 * np.sin(2.0 * np.pi * (0.09 + 0.02 * idx) * t + idx)
            sig_l = np.sin(2.0 * np.pi * f * t + ph_l) + 0.22 * np.sin(2.0 * np.pi * (f * 2.0) * t + ph_l * 1.3)
            sig_r = np.sin(2.0 * np.pi * (f * detune) * t + ph_r) + 0.22 * np.sin(2.0 * np.pi * (f * 2.0 / detune) * t + ph_r * 1.3)
            chord_l += weight * lfo * sig_l
            chord_r += weight * lfo * sig_r

        left[i0:i1] += chord_l * env
        right[i0:i1] += chord_r * env

    bed = np.column_stack([left, right])
    bed = _one_pole_lp(bed, cutoff_hz=680.0, sr=sr)
    bed = _stereo_wash(bed, sr=sr)
    peak = np.max(np.abs(bed)) + 1e-9
    return _fade_edges(bed / peak * 0.22, attack_s=0.8, release_s=1.2, sr=sr)


def synth_cue(kind, intensity=1.0, pan=0.0, duration=None, seed=0, sr=SR):
    """Synthesize a single stereo sound effect cue at 48 kHz."""
    kind = (kind or "tap").strip().lower()
    gain = float(np.clip(intensity, 0.05, 2.0))
    rng = np.random.default_rng(101 + abs(hash((kind, seed))) % 10000)

    if kind == "tap":
        n = int((duration or 0.045) * sr)
        x = rng.standard_normal(n) * np.exp(-np.linspace(0, 9.5, n))
        x = np.convolve(x, np.ones(18) / 18, "same")
        x /= np.max(np.abs(x)) + 1e-9
        return _stereo_pan(x * 0.045 * gain, pan)

    if kind == "tick":
        n = int((duration or 0.038) * sr)
        t = np.arange(n, dtype=np.float64) / sr
        # Crisp watch/counter tick: short damped 1.4 kHz + 2.9 kHz woody transient
        x = (0.7 * np.sin(2 * np.pi * 1380 * t) + 0.3 * np.sin(2 * np.pi * 2850 * t)) * np.exp(-t * 135.0)
        x /= np.max(np.abs(x)) + 1e-9
        return _fade_edges(_stereo_pan(x * 0.048 * gain, pan), 0.001, 0.008, sr)

    if kind == "pop":
        n = int((duration or 0.095) * sr)
        t = np.arange(n, dtype=np.float64) / sr
        # Warm marimba/bubble upward-then-soft pitch pop
        freq = 250.0 + 230.0 * np.exp(-t * 36.0)
        phase = 2.0 * np.pi * np.cumsum(freq) / sr
        x = np.sin(phase) * np.exp(-t * 34.0)
        x /= np.max(np.abs(x)) + 1e-9
        return _fade_edges(_stereo_pan(x * 0.072 * gain, pan), 0.002, 0.02, sr)

    if kind in ("air", "whoosh", "pan"):
        dur = duration or (0.30 if kind == "air" else 0.46)
        n = int(dur * sr)
        t = np.linspace(0.0, 1.0, n)
        noise = rng.standard_normal(n)
        # Smooth swept low-pass + high-pass (soft velvet air, zero harsh hiss)
        low1 = _one_pole_lp(noise, 950.0 if kind == "whoosh" else 620.0, sr)
        low2 = _one_pole_lp(low1, 180.0, sr)
        band = low1 - 0.72 * low2
        # Add subtle tonal air body so camera movement feels physical
        f_glide = 130.0 + 150.0 * np.sin(np.pi * t)
        tonal = 0.22 * np.sin(2.0 * np.pi * np.cumsum(f_glide) / sr)
        env = np.sin(np.pi * t) ** 1.7
        mono = (band / (np.max(np.abs(band)) + 1e-9) + tonal) * env
        mono /= np.max(np.abs(mono)) + 1e-9
        amp = (0.035 if kind == "air" else 0.075) * gain
        # Dynamic stereo pan glide across the whoosh
        p0 = np.clip(pan - 0.35, -0.9, 0.9)
        p1 = np.clip(pan + 0.35, -0.9, 0.9)
        angles = (np.linspace(p0, p1, n) + 1.0) * (np.pi / 4.0)
        return np.column_stack([mono * np.cos(angles), mono * np.sin(angles)]) * amp

    if kind == "zoom":
        dur = duration or 0.54
        n = int(dur * sr)
        t = np.linspace(0.0, 1.0, n)
        noise = _one_pole_lp(rng.standard_normal(n), 780.0, sr)
        noise /= np.max(np.abs(noise)) + 1e-9
        f_glide = 92.0 + 190.0 * (t ** 1.4)
        body = np.sin(2.0 * np.pi * np.cumsum(f_glide) / sr)
        env = np.sin(np.pi * t) ** 1.5
        mono = (0.58 * noise + 0.42 * body) * env
        mono /= np.max(np.abs(mono)) + 1e-9
        return _stereo_pan(mono * 0.078 * gain, pan)

    if kind in ("impact", "boom", "sub_drop"):
        dur = duration or (1.15 if kind == "sub_drop" else (0.95 if kind == "boom" else 0.72))
        n = int(dur * sr)
        t = np.arange(n, dtype=np.float64) / sr
        f_start = 128.0 if kind == "sub_drop" else (105.0 if kind == "boom" else 94.0)
        f_end = 28.0 if kind == "sub_drop" else 33.0
        decay = 4.2 if kind == "sub_drop" else (4.8 if kind == "boom" else 6.5)
        freq = f_end + (f_start - f_end) * np.exp(-t * 11.5)
        phase = 2.0 * np.pi * np.cumsum(freq) / sr
        sub = np.tanh(1.45 * np.sin(phase)) * np.exp(-t * decay)
        # Soft low-passed air bloom on impact
        thud = _one_pole_lp(rng.standard_normal(n), 420.0 if kind == "boom" else 310.0, sr)
        thud = (thud / (np.max(np.abs(thud)) + 1e-9)) * np.exp(-t * (6.0 if kind == "boom" else 12.0))
        mono = 0.76 * sub + 0.24 * thud
        mono /= np.max(np.abs(mono)) + 1e-9
        amp = (0.155 if kind == "boom" else 0.135) * gain
        return _stereo_wash(_fade_edges(_stereo_pan(mono * amp, pan), 0.005, 0.06, sr), sr)

    if kind == "riser":
        dur = duration or 1.15
        n = int(dur * sr)
        t = np.linspace(0.0, 1.0, n)
        f1 = 110.0 * (2.0 ** (t * 1.25))
        f2 = 164.81 * (2.0 ** (t * 1.25))
        harm = 0.6 * np.sin(2 * np.pi * np.cumsum(f1) / sr) + 0.4 * np.sin(2 * np.pi * np.cumsum(f2) / sr)
        air = _one_pole_lp(rng.standard_normal(n), 1100.0, sr)
        air /= np.max(np.abs(air)) + 1e-9
        env = (t ** 2.1) * np.sin(np.pi * np.minimum(1.0, (1.0 - t) * 14.0 + 0.01))
        mono = (0.55 * harm + 0.45 * air) * (t ** 2.0)
        mono /= np.max(np.abs(mono)) + 1e-9
        return _fade_edges(_stereo_pan(mono * 0.082 * gain, pan), 0.04, 0.03, sr)

    if kind == "rumble":
        dur = duration or 1.90
        n = int(dur * sr)
        t = np.arange(n, dtype=np.float64) / sr
        noise = _one_pole_lp(rng.standard_normal(n), 95.0, sr)
        noise /= np.max(np.abs(noise)) + 1e-9
        drone = 0.55 * np.sin(2 * np.pi * 46.25 * t) + 0.45 * np.sin(2 * np.pi * 69.3 * t + 0.6 * np.sin(2 * np.pi * 3.2 * t))
        env = np.sin(np.pi * np.linspace(0.0, 1.0, n)) ** 1.1
        mono = (0.55 * noise + 0.45 * drone) * env
        mono /= np.max(np.abs(mono)) + 1e-9
        return _fade_edges(_stereo_pan(mono * 0.095 * gain, pan), 0.08, 0.12, sr)

    if kind == "chime":
        dur = duration or 0.85
        n = int(dur * sr)
        t = np.arange(n, dtype=np.float64) / sr
        # Warm celesta fifth (D5 + A5 + soft F#6/E6 shimmer)
        x = (
            0.55 * np.sin(2 * np.pi * 587.33 * t) * np.exp(-t * 4.5)
            + 0.30 * np.sin(2 * np.pi * 880.00 * t) * np.exp(-t * 6.0)
            + 0.15 * np.sin(2 * np.pi * 1318.51 * t) * np.exp(-t * 8.5)
        )
        x /= np.max(np.abs(x)) + 1e-9
        return _stereo_wash(_fade_edges(_stereo_pan(x * 0.072 * gain, pan), 0.004, 0.05, sr), sr)

    if kind == "shimmer":
        dur = duration or 1.25
        n = int(dur * sr)
        out = np.zeros((n, 2), dtype=np.float64)
        notes = (587.33, 659.25, 880.00, 1046.50, 1318.51)   # D5 E5 A5 C6 E6
        for idx, f in enumerate(notes):
            i0 = int(idx * 0.065 * sr)
            if i0 >= n:
                break
            m = n - i0
            t = np.arange(m, dtype=np.float64) / sr
            note = np.sin(2 * np.pi * f * t) * np.exp(-t * (4.2 + 0.5 * idx))
            p = np.clip(pan + (-0.45 + 0.22 * idx), -0.85, 0.85)
            out[i0:] += _fade_edges(_stereo_pan(note, p), 0.003, 0.04, sr)
        out /= np.max(np.abs(out)) + 1e-9
        return _stereo_wash(out * 0.078 * gain, sr)

    if kind == "pulse":
        dur = duration or 0.42
        n = int(dur * sr)
        t = np.arange(n, dtype=np.float64) / sr
        # Rhythmic magnetic pulsar ping
        x = np.zeros(n, dtype=np.float64)
        for offset, amp_k in ((0.0, 1.0), (0.16, 0.55)):
            i0 = int(offset * sr)
            if i0 < n:
                tt = t[: n - i0]
                ping = (0.65 * np.sin(2 * np.pi * 330.0 * tt) + 0.35 * np.sin(2 * np.pi * 660.0 * tt)) * np.exp(-tt * 18.0)
                x[i0:] += amp_k * ping
        x /= np.max(np.abs(x)) + 1e-9
        return _stereo_wash(_fade_edges(_stereo_pan(x * 0.068 * gain, pan), 0.003, 0.03, sr), sr)

    # Fallback gentle tap
    return synth_cue("tap", intensity=gain, pan=pan, sr=sr)


def _norm_tok(w):
    return re.sub(r"[^\w]+", "", str(w).lower())


def resolve_cue_time(spec, scenes, words, total_dur):
    """Resolve a ## Sound anchor into seconds:
      - '12.40'                 -> 12.40s
      - '@s05+1.20' / '@s05'    -> scene s05 start + 1.20s
      - '@s05:iron'             -> exact start of word/phrase 'iron' in scene s05 (fallback: midpoint)
      - '@s06:supernova-0.90'   -> 0.90s before spoken 'supernova' in scene s06
    """
    raw = spec.strip()
    if not raw.startswith("@"):
        return max(0.0, min(total_dur, float(raw)))

    body = raw[1:]
    offset = 0.0
    m_off = re.search(r"([+-]\d+(?:\.\d+)?)\s*$", body)
    if m_off:
        offset = float(m_off.group(1))
        body = body[: m_off.start()].strip()

    sid, _, phrase = body.partition(":")
    sid = sid.strip()
    phrase = phrase.strip()
    sc = next((s for s in scenes if s["id"] == sid), None)
    if sc is None:
        return max(0.0, min(total_dur, offset))

    if not phrase:
        return max(0.0, min(total_dur, sc["start"] + offset))

    targets = [_norm_tok(t) for t in phrase.split() if _norm_tok(t)]
    local_words = [w for w in words if w["end"] > sc["start"] and w["start"] < sc["end"]]
    if targets and local_words:
        toks = [_norm_tok(w["text"]) for w in local_words]
        k = len(targets)
        for i in range(len(toks) - k + 1):
            if toks[i:i + k] == targets:
                return max(0.0, min(total_dur, float(local_words[i]["start"]) + offset))
        # Prefix / substring match fallback (e.g. 'quarter' matching 'quarter-second' or 'kilometers')
        for i, tok in enumerate(toks):
            if tok.startswith(targets[0]) or targets[0] in tok:
                return max(0.0, min(total_dur, float(local_words[i]["start"]) + offset))

    # Proportional fallback when Voice: none or phrase not aligned
    fallback = sc["start"] + 0.35 * (sc["end"] - sc["start"]) + offset
    return max(0.0, min(total_dur, fallback))


def parse_sound_line(line, line_no=0):
    """Parse '- @s05:iron: rumble 0.8 2.2s pan=-0.3' -> dict(anchor, kind, intensity, duration, pan)."""
    s = re.sub(r"^-\s*", "", line.strip())
    # Split on the LAST ': ' or ':' that separates anchor from cue spec
    # Anchors look like '12.4', '@s01', '@s01+0.5', '@s05:iron', '@s06:quarter of a second-0.4'
    m = re.match(r"^(@[A-Za-z0-9_-]+(?::[^:]+?)?(?:[+-]\d+(?:\.\d+)?)?|\d+(?:\.\d+)?)\s*:\s*(.+)$", s)
    if not m:
        raise ValueError(f"script.md line {line_no}: sound cue must look like '- @s03:word: chime 0.8', got '{line.strip()}'")
    anchor, rest = m.group(1).strip(), m.group(2).strip()
    tokens = rest.split()
    if not tokens:
        raise ValueError(f"script.md line {line_no}: missing sound effect name in '{line.strip()}'")
    kind = tokens[0].lower()
    intensity = 1.0
    duration = None
    pan = 0.0
    for tok in tokens[1:]:
        low = tok.lower()
        if low.startswith("pan="):
            pan = float(low.split("=", 1)[1])
        elif low.startswith("dur="):
            duration = float(low.split("=", 1)[1].rstrip("s"))
        elif low.endswith("s") and re.fullmatch(r"\d+(?:\.\d+)?s", low):
            duration = float(low[:-1])
        elif re.fullmatch(r"\d+(?:\.\d+)?", low):
            intensity = float(low)
    return {"anchor": anchor, "kind": kind, "intensity": intensity, "duration": duration, "pan": pan, "line": line_no}


# ---------- rhythmic "pulse" score (Music: pulse[:style]) ----------

PULSE_STYLES = {
    # style: default bpm, default mode, swing (0.5 = straight), short description
    "drive": {"bpm": 112, "mode": "minor", "swing": 0.5, "desc": "four-on-the-floor launch energy"},
    "lofi": {"bpm": 84, "mode": "major", "swing": 0.62, "desc": "swung boom-bap, soft keys, vinyl"},
    "piano": {"bpm": 76, "mode": "major", "swing": 0.5, "desc": "gentle piano arpeggios, no drums until the peak"},
    "tech": {"bpm": 124, "mode": "minor", "swing": 0.5, "desc": "precise 16th arps, tight hats, sub bass"},
    "playful": {"bpm": 118, "mode": "major", "swing": 0.55, "desc": "bouncy marimba, claps, pizzicato bass"},
}
# section name -> (energy 0..3, mode override or None)
PULSE_SECTIONS = {
    "intro": (1, None), "tension": (1, "minor"), "build": (2, "minor"), "drive": (2, None),
    "drop": (0, None), "quiet": (0, None), "lift": (3, "major"), "peak": (3, "major"),
    "calm": (1, "major"), "outro": (-1, "major"),
}
_PROG = {
    "minor": [(45, (57, 60, 64)), (41, (57, 60, 65)), (48, (55, 60, 64)), (43, (55, 59, 62))],   # Am F C G
    "major": [(48, (60, 64, 67)), (43, (59, 62, 67)), (45, (57, 60, 64)), (41, (57, 60, 65))],   # C G Am F
}
_PROG7 = {   # jazzier voicings for lofi / piano
    "minor": [(45, (55, 60, 64, 67)), (38, (53, 57, 60, 64)), (43, (53, 59, 62, 65)), (48, (55, 59, 64, 67))],  # Am7 Dm9 G9 Cmaj7
    "major": [(41, (57, 60, 64, 67)), (43, (55, 59, 62, 65)), (40, (55, 59, 62, 67)), (45, (55, 60, 64, 67))],  # Fmaj7 G7 Em7 Am7
}


def _midi_hz(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def _env(n, attack, decay, sustain=0.0, sr=SR):
    t = np.arange(n) / sr
    e = np.minimum(1.0, t / max(attack, 1e-4)) * (sustain + (1.0 - sustain) * np.exp(-t / max(decay, 1e-4)))
    r = min(n, int(0.02 * sr))
    if r > 1:
        e[-r:] *= np.linspace(1.0, 0.0, r)
    return e


class _Bus:
    def __init__(self, n, sr):
        self.l = np.zeros(n)
        self.r = np.zeros(n)
        self.n, self.sr = n, sr

    def add(self, sig, t, pan=0.0, gain=1.0):
        i = int(round(t * self.sr))
        if i >= self.n or i + len(sig) <= 0:
            return
        if i < 0:
            sig, i = sig[-i:], 0
        sig = sig[: self.n - i] * gain
        self.l[i:i + len(sig)] += sig * np.sqrt(0.5 * (1.0 - pan))
        self.r[i:i + len(sig)] += sig * np.sqrt(0.5 * (1.0 + pan))


def _kick(sr, punch=1.0):
    n = int(0.34 * sr); t = np.arange(n) / sr
    f = 46 + 120 * punch * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 9)


def _noise_hit(rng, sr, dur, decay, hp=True):
    n = int(dur * sr)
    x = rng.standard_normal(n)
    if hp:
        x = np.diff(np.concatenate([[0.0], x]))
    return x * np.exp(-np.arange(n) / sr / decay)


def _snare(rng, sr):
    n = int(0.22 * sr); t = np.arange(n) / sr
    return 0.5 * _noise_hit(rng, sr, 0.22, 0.05) + 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)


def _clap(rng, sr):
    n = int(0.25 * sr); t = np.arange(n) / sr
    x = np.diff(np.concatenate([[0.0], rng.standard_normal(n)]))
    e = sum(np.exp(-np.maximum(0.0, t - o) * 60) * (t >= o) for o in (0.0, 0.011, 0.022)) + 0.6 * np.exp(-t * 14)
    return x * e * 0.6


def _tone(midi, dur, sr, partials=((1, 1.0), (2, 0.35)), attack=0.004, decay=0.25, sustain=0.0, square=0.0):
    n = max(1, int(dur * sr)); t = np.arange(n) / sr; f = _midi_hz(midi)
    x = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in partials)
    if square:
        x = x + square * np.sign(np.sin(2 * np.pi * f * t))
    return x * _env(n, attack, decay, sustain, sr)


def _pad(midis, dur, sr, rng):
    n = max(1, int(dur * sr)); t = np.arange(n) / sr
    x = np.zeros(n)
    for m in midis:
        for det in (-0.1, 0.0, 0.1):
            f = _midi_hz(m + det)
            x += np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    a = np.minimum(1.0, t / 0.5) * np.minimum(1.0, (dur - t) / 0.5)
    return x * np.clip(a, 0, 1) / max(1, len(midis) * 3)


def _riser(rng, dur, sr):
    n = max(1, int(dur * sr)); t = np.arange(n) / sr
    sweep = np.sin(2 * np.pi * np.cumsum(300 + 2600 * (t / dur) ** 2) / sr)
    return (0.5 * rng.standard_normal(n) * 0.25 + sweep * 0.3) * (t / dur) ** 2.5


def parse_music_arc(spec):
    """'tension@0, drive@s02, drop@s03, lift@s03:sign, outro@s08:start' -> [(name, anchor), ...]."""
    out = []
    for part in (spec or "").split(","):
        part = part.strip()
        if not part:
            continue
        name, _, anchor = part.partition("@")
        name = name.strip().lower()
        if name not in PULSE_SECTIONS:
            raise ValueError(f"Music arc section '{name}' must be one of {', '.join(PULSE_SECTIONS)}")
        anchor = anchor.strip() or "0"
        if not anchor.startswith("@") and not re.fullmatch(r"\d+(?:\.\d+)?", anchor):
            anchor = "@" + anchor
        out.append((name, anchor))
    return out


def synth_pulse_score(duration, style="drive", bpm=None, sections=None, sr=SR):
    """Rhythmic music bed that follows the story arc.
    sections: [(start_seconds, name), ...] with names from PULSE_SECTIONS; default intro -> drive -> outro."""
    style = (style or "drive").lower()
    if style not in PULSE_STYLES:
        raise ValueError(f"pulse style must be one of {', '.join(PULSE_STYLES)}, got '{style}'")
    cfg = PULSE_STYLES[style]
    bpm = float(bpm or cfg["bpm"])
    beat = 60.0 / bpm
    n = max(1, int(round(duration * sr)))
    rng = np.random.default_rng(int(hashlib.md5(f"{style}{bpm}".encode()).hexdigest()[:8], 16))
    bus = _Bus(n, sr)
    if not sections:
        sections = [(0.0, "intro"), (min(duration, 4 * beat * 2), "drive")]
        if duration > 8 * beat * 2:
            sections.append((max(0.0, duration - 4 * beat * 2), "outro"))
    sections = sorted((max(0.0, float(t)), nm) for t, nm in sections if t < duration)
    if not sections or sections[0][0] > 0.05:
        sections.insert(0, (0.0, "intro"))
    prog_bank = _PROG7 if style in ("lofi", "piano") else _PROG
    kick_s, clap_s, snare_s = _kick(sr), _clap(rng, sr), _snare(rng, sr)
    prev_energy = 0
    for si, (t0, name) in enumerate(sections):
        t1 = sections[si + 1][0] if si + 1 < len(sections) else duration
        energy, mode = PULSE_SECTIONS[name]
        mode = mode or cfg["mode"]
        prog = prog_bank[mode]
        if energy == -1:   # outro: one hit, then the tonic rings out
            root, tones = prog[0]
            bus.add(kick_s, t0, gain=1.1)
            bus.add(_pad([root + 12] + list(tones), max(0.5, t1 - t0), sr, rng), t0, gain=1.4)
            bus.add(_tone(root, min(3.0, t1 - t0), sr, decay=1.2), t0, gain=0.5)
            continue
        if energy >= 2 and prev_energy < 2:
            bus.add(kick_s, t0, gain=1.15)
        if si + 1 < len(sections) and PULSE_SECTIONS[sections[si + 1][1]][0] >= 2 and energy <= 1:
            rdur = min(2.0, t1 - t0)
            bus.add(_riser(rng, rdur, sr), t1 - rdur, gain=0.7)
        gain = 1.12 if energy == 3 else 1.0
        bar = 4 * beat
        b = 0
        tb = t0
        while tb < t1 - 0.02:
            root, tones = prog[b % len(prog)]
            bar_len = min(bar, t1 - tb)
            bus.add(_pad(tones, bar_len, sr, rng), tb, gain=(0.55 if energy == 0 else 0.9) * gain)
            for k in range(4):
                tk = tb + k * beat
                if tk >= t1 - 0.02:
                    break
                off = tk + beat * cfg["swing"]   # swung offbeat
                if style == "piano":
                    arp = list(tones) + [tones[1] + 12]
                    if energy >= 1:
                        for e8 in range(2):
                            bus.add(_tone(arp[(k * 2 + e8) % len(arp)] + 12, beat * 1.5, sr, ((1, 1), (2, .4), (3, .15), (4, .08)), 0.003, 0.6),
                                    tk + e8 * beat / 2, pan=-0.3 + 0.2 * e8, gain=0.22 * gain)
                    if k == 0:
                        bus.add(_tone(root, bar_len, sr, decay=1.5), tk, gain=0.35 * gain)
                    if energy == 3 and k in (0, 2):
                        bus.add(kick_s, tk, gain=0.35)
                    continue
                if energy == 0:
                    continue
                # drums
                if style == "drive":
                    if energy >= 2 or k in (0, 2):
                        bus.add(kick_s, tk, gain=0.85 * gain)
                    bus.add(_noise_hit(rng, sr, 0.1, 0.035) * 0.3, off, pan=0.35, gain=gain)
                    if energy >= 2 and k in (1, 3):
                        bus.add(clap_s, tk, pan=-0.1, gain=0.32 * gain)
                elif style == "lofi":
                    if k == 0 or (k == 2 and energy >= 2):
                        bus.add(kick_s, tk, gain=0.7)
                    if k == 2 and energy >= 2:
                        bus.add(kick_s, off, gain=0.45)
                    if k in (1, 3):
                        bus.add(snare_s, tk, gain=0.35 * gain)
                    bus.add(_noise_hit(rng, sr, 0.08, 0.02) * 0.22, tk, pan=0.3)
                    bus.add(_noise_hit(rng, sr, 0.08, 0.02) * 0.16, off, pan=0.3)
                elif style == "tech":
                    if k in (0, 2) or energy >= 3:
                        bus.add(kick_s, tk, gain=0.8 * gain)
                    for s16 in range(4):
                        bus.add(_noise_hit(rng, sr, 0.05, 0.012) * (0.22 if s16 % 2 else 0.12), tk + s16 * beat / 4, pan=0.4)
                elif style == "playful":
                    if k in (0, 2):
                        bus.add(kick_s, tk, gain=0.75 * gain)
                    if k in (1, 3) and energy >= 2:
                        bus.add(clap_s, tk, gain=0.3 * gain)
                    bus.add(_noise_hit(rng, sr, 0.06, 0.02) * 0.18, off, pan=0.35)
                # bass
                if style == "lofi":
                    if k in (0, 2):
                        bus.add(_tone(root, beat * 1.6, sr, ((1, 1), (2, .2)), 0.01, 0.5), tk, gain=0.35)
                elif style == "playful":
                    bus.add(_tone(root + (12 if k % 2 else 0), beat * 0.5, sr, ((1, 1), (2, .5), (3, .2)), 0.002, 0.08), tk, gain=0.33 * gain)
                elif style == "tech":
                    bus.add(_tone(root - 12, beat * 0.95, sr, ((1, 1),), 0.003, 0.4, 0.6), tk, gain=0.3 * gain)
                else:
                    for e8 in range(2 if energy >= 2 else 1):
                        bus.add(_tone(root + 12 * e8, beat / 2 * 0.95, sr, ((1, 1), (2, .35)), 0.004, 0.18, 0.3, 0.12),
                                tk + e8 * beat / 2, gain=0.32 * gain)
                # chords / melody
                arp = list(tones) + [tones[0] + 12]
                if style == "lofi" and k in (0, 2):
                    bus.add(sum(_tone(m, beat * 1.9, sr, ((1, 1), (3, .12), (7, .03)), 0.01, 0.9) for m in tones) * 0.5,
                            tk + 0.02, pan=-0.2, gain=0.2)
                if energy >= 3 or (style == "tech" and energy >= 2):
                    if style == "playful":
                        bus.add(_tone(arp[k % len(arp)] + 12, beat * 0.6, sr, ((1, 1), (4, .45), (10, .1)), 0.001, 0.09),
                                off, pan=0.4, gain=0.35)
                    else:
                        steps = 4
                        for s16 in range(steps):
                            bus.add(_tone(arp[(k * steps + s16) % len(arp)] + 12, beat / steps * 1.5, sr,
                                          ((1, 1), (2, .45), (3, .25), (4, .12)), 0.002, 0.12),
                                    tk + s16 * beat / steps, pan=0.5 if s16 % 2 else -0.5, gain=0.13)
            b += 1
            tb += bar
        prev_energy = energy
    if style == "lofi":   # vinyl crackle bed
        crack = np.zeros(n)
        idx = rng.integers(0, n, size=int(duration * 18))
        crack[idx] = rng.uniform(-1, 1, size=len(idx))
        bus.l += crack * 0.05
        bus.r += np.roll(crack, 37) * 0.05
    bed = np.column_stack([bus.l, bus.r])
    bed = np.tanh(bed * 1.5) / 1.5
    peak = np.max(np.abs(bed)) + 1e-9
    return _fade_edges(bed / peak * 0.5, attack_s=0.02, release_s=1.0, sr=sr)
