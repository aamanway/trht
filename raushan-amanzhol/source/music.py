import numpy as np, wave, sys
SR = 44100
TOTAL = float(sys.argv[1]) if len(sys.argv) > 1 else 153.5
N = int(SR * (TOTAL + 1))
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(1)

def mf(m): return 440.0 * 2 ** ((m - 69) / 12)

def add(sig, t0, gain=1.0, pan=0.0):
    i0 = int(t0 * SR)
    if i0 >= N: return
    sig = sig[:N - i0]
    L[i0:i0 + len(sig)] += sig * gain * (1 - pan) * 0.5 * 2 ** 0.5
    R[i0:i0 + len(sig)] += sig * gain * (1 + pan) * 0.5 * 2 ** 0.5

def pluck(m, dur=2.0, bright=0.6, decay=0.996):
    f = mf(m); P = max(2, int(SR / f)); n = int(SR * dur)
    y = np.zeros(n + P + 1)
    burst = rng.uniform(-1, 1, P)
    # soften the burst for warmer timbre
    for _ in range(int((1 - bright) * 4)): burst = 0.5 * (burst + np.roll(burst, 1))
    y[:P] = burst
    k = P
    while k < n + P:
        e = min(k + P, n + P)
        seg_ = y[k - P:e - P]; prev = y[k - P - 1:e - P - 1] if k - P - 1 >= 0 else np.concatenate([[0], y[k - P:e - P - 1]])
        y[k:e] = decay * 0.5 * (seg_ + prev)
        k = e
    out = y[P:P + n]
    env = np.ones(n); env[-int(0.05 * SR):] = np.linspace(1, 0, int(0.05 * SR))
    return out * env * 0.6

def dombra(m, dur=1.6):
    # dombra: bright pluck + faint drone a fourth below
    return pluck(m, dur, 0.75, 0.9965) + 0.25 * pluck(m - 5, dur, 0.5, 0.995)

def piano(m, dur=2.5):
    t = np.arange(int(SR * dur)) / SR; f = mf(m)
    s = sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (1.2 + h * 0.8)) for h, a in [(1, 1), (2, 0.45), (3, 0.2), (4, 0.1)])
    att = np.minimum(1, t / 0.005)
    return s * att * 0.35

def pad(notes, dur, gain=0.12, attack=1.2, release=1.2, vib=0.0):
    t = np.arange(int(SR * dur)) / SR
    s = np.zeros_like(t)
    for m in notes:
        for det in (-0.07, 0.0, 0.07):
            f = mf(m + det)
            ph = 2 * np.pi * f * t + (vib * np.sin(2 * np.pi * 5.2 * t) if vib else 0)
            s += np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    env = np.minimum(1, t / attack) * np.minimum(1, (dur - t) / release)
    return s * env * gain / (len(notes) * 3)

CH = {'D': [50, 57, 62, 66], 'A': [45, 57, 61, 64], 'Bm': [47, 59, 62, 66], 'G': [43, 55, 59, 62],
      'Em': [40, 52, 55, 59], 'F#': [42, 54, 58, 61], 'A7': [45, 55, 61, 64]}

MEL = [(69, 1), (66, .5), (69, .5), (71, 1), (69, 1), (66, 1), (64, .5), (62, .5), (64, 2),
       (69, 1), (71, .5), (73, .5), (74, 1.5), (73, .5), (71, 1), (69, 1), (66, 2),
       (67, 1), (66, .5), (64, .5), (66, 1), (69, 1), (71, 1), (69, .5), (66, .5), (64, 2),
       (62, 1), (64, .5), (66, .5), (69, 1), (66, 1), (64, 1.5), (66, .5), (62, 2)]
PROG = ['D', 'A', 'D', 'Bm', 'G', 'D', 'Em', 'A']  # one chord per 4 beats

def section_major(t0, beat, reps, mel_gain=0.9, pad_gain=0.12, arp=True, strings=False, half=False):
    t = t0
    prog = PROG[:4] if half else PROG
    mel = MEL[:17] if half else MEL
    for r_ in range(reps):
        for i, ch in enumerate(prog):
            ct = t + i * 4 * beat
            add(pad(CH[ch], 4 * beat + 1.0, pad_gain * (1.6 if strings else 1), 0.6, 1.0, vib=0.004 if strings else 0), ct, 1, 0.0)
            if arp:
                notes = CH[ch]
                for j, k in enumerate([0, 1, 2, 3, 2, 1, 2, 3]):
                    add(pluck(notes[k] + 12, 1.2, 0.5, 0.993), ct + j * beat / 2, 0.22, -0.3 + 0.15 * (j % 2))
            add(pluck(CH[ch][0] - 12 if CH[ch][0] > 40 else CH[ch][0], 2.5, 0.4, 0.997), ct, 0.5, 0.0)
        mt = t
        for m, b in mel:
            add(dombra(m, max(1.2, b * beat + 0.6)), mt, mel_gain, 0.15)
            mt += b * beat
        t += 32 * beat
    return t

# ---------------- TITLE + S1-S3 : 0 .. 56  (72 BPM)
beat = 60 / 72
add(dombra(69, 3), 0.6, 0.9)                       # first lonely note
add(pad(CH['D'], 6, 0.10, 2.5, 1.5), 0.0)
beat = 50.0 / 64
section_major(6.0, beat, 2, 0.85, 0.11)        # 6 .. 59.3 (two passes)
# rain bed for scene 1 (6..25)
n = int(19 * SR); noise = rng.normal(0, 1, n)
for _ in range(3): noise = 0.5 * (noise + np.roll(noise, 1))
env = np.minimum(1, np.arange(n) / (2 * SR)) * np.minimum(1, (n - np.arange(n)) / (2 * SR))
add(noise * env * 0.035, 7.0, 1, 0)

# ---------------- S4-S5 : 56 .. 89  minor, 60 BPM
t0 = 56.0; beat = 1.0
MPROG = ['Bm', 'G', 'Em', 'F#']
MMEL = [(71, 2), (69, 1), (66, 1), (67, 2), (66, 1), (64, 1), (64, 2), (66, 1), (67, 1), (66, 4),
        (74, 2), (73, 1), (71, 1), (69, 2), (67, 1), (66, 1), (64, 2), (66, 1), (61, 1), (62, 4)]
ct = t0
for r_ in range(4):
    for ch in MPROG:
        add(pad(CH[ch], 2 * 2 + 1.5, 0.13, 1.0, 1.2, vib=0.003), ct, 1, 0)
        add(piano(CH[ch][0] - 12 + 12, 3.5), ct, 0.6, -0.2)
        ct += 2.0
mt = t0 + 0.5
for k in range(1):
    for m, b in MMEL:
        add(piano(m, max(2.0, b + 0.8)), mt, 0.9, 0.2)
        mt += b * 0.8
# heart crack accent at S5 t=6.2 -> 78.2
add(piano(35, 4), 72 + 6.3, 1.2, 0)
# grandmother: soft dombra returns (S5 lt 10.. -> 82..)
for i, m in enumerate([69, 66, 69, 71, 69]):
    add(dombra(m, 2.0), 83.0 + i * 0.9, 0.55, 0.1)

# ---------------- S6 : 89 .. 107  major again, fuller
beat = 60 / 72
add(pad(CH['D'], 3, 0.08, 1.5, 1.0), 89.0)
section_major(90.0, beat, 1, 0.95, 0.13, arp=True, strings=True, half=True)   # 90 .. 103.3
add(pad(CH['D'], 5, 0.14, 1.0, 2.0, vib=0.004), 103.0)
add(dombra(74, 3), 103.4, 0.8)

# ---------------- S7a/S7b : 107 .. 131.5  waltz 3/4 at 120 BPM
t0 = 107.0; b = 0.5
WPROG = ['D', 'D', 'G', 'D', 'Bm', 'Em', 'A7', 'D'] * 3
WMEL = [[(69, 2), (66, 1)], [(69, 1), (71, 1), (73, 1)], [(74, 3)], [(71, 2), (69, 1)],
        [(66, 2), (64, 1)], [(62, 1), (64, 1), (66, 1)], [(64, 3)], [(62, 3)]]
for i, ch in enumerate(WPROG):
    bt = t0 + i * 3 * b
    if bt > 131.0: break
    g = 1.0 if bt < 119 else 0.6
    add(pluck(CH[ch][0], 1.0, 0.5, 0.995), bt, 0.55 * g)
    for j in (1, 2):
        for m in CH[ch][1:]:
            add(pluck(m + 12, 0.5, 0.6, 0.99), bt + j * b, 0.14 * g, 0.2)
    add(pad(CH[ch], 3 * b + 0.6, 0.08 * g, 0.2, 0.4), bt)
    mt = bt
    for m, d in WMEL[i % 8]:
        add(dombra(m + (12 if (i // 8) == 1 else 0), d * b + 0.5), mt, 0.75 * g, -0.1)
        mt += d * b

# ---------------- FINAL : 131.5 .. 153.5
add(pad(CH['D'], 12, 0.09, 3, 3), 131.0)
add(pad(CH['G'], 6, 0.07, 2, 2), 140.5)
for i, m in enumerate([62, 66, 69, 74]):
    add(piano(m, 4), 133 + i * 2.2, 0.5, 0)
for i, (m, d) in enumerate([(69, 0.9), (66, 0.45), (69, 0.45), (71, 2.5)]):
    add(dombra(m, 3.0), 149.2 + sum(x[1] for x in [(69, 0.9), (66, 0.45), (69, 0.45), (71, 2.5)][:i]), 0.85, 0)

# --- section duck: silence old material where new sections begin (crossfade)
def duck(t_from, t_to, fade=0.8):
    a = int(t_from * SR); b_ = int(t_to * SR)
    pass

mix = np.stack([L, R])
# simple reverb via FFT convolution with decaying noise
ir_len = int(2.2 * SR)
tt = np.arange(ir_len) / SR
ir = rng.normal(0, 1, (2, ir_len)) * np.exp(-tt * 3.2)
ir[:, :int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
ir /= np.sqrt((ir ** 2).sum(axis=1, keepdims=True))
nfft = 1 << int(np.ceil(np.log2(N + ir_len)))
wet = np.stack([np.fft.irfft(np.fft.rfft(mix[c], nfft) * np.fft.rfft(ir[c], nfft), nfft)[:N] for c in range(2)])
out = mix * 0.8 + wet * 0.35
# global fades
tt = np.arange(N) / SR
out *= np.minimum(1, tt / 1.0) * np.clip((TOTAL - tt) / 2.0, 0, 1)
out /= np.max(np.abs(out)) + 1e-9
out *= 0.89
pcm = (out.T * 32767).astype(np.int16)
with wave.open('music.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', N / SR)
