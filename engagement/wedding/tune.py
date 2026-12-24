"""The wedding tune: an original happy melody played with sampled instruments (Fluid R3, MIT licence) and a dholak made here.
python tune.py <out dir>      needs fluidsynth, ffmpeg, mido, scipy. Writes wedding.wav (joyful) and gentle.wav (the same tune, softer)."""
import sys, os, subprocess, numpy as np, mido
from scipy.signal import fftconvolve, butter, sosfilt
OUT = sys.argv[1]; SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'; SR = 44100
DEG = {1: 0, 2: 2, 3: 4, 4: 5, 5: 7, 6: 9, 7: 11}
note = lambda d, base=62: base + DEG[(d - 1) % 7 + 1] + 12 * ((d - 1) // 7)          # degree of D major; 8 is the high Sa
def line(s):                                                                        # bars of eight: number = note, - = hold, . = rest
    out = []
    for i, t in enumerate(s.replace('|', ' ').split()):
        if t == '-':
            if out: out[-1][2] += 1
        elif t != '.': out.append([i, int(t), 1])
    return out
A = line('5 - 6 5 3 - 5 - | 6 - 8 6 5 - - - | 6 - 6 5 4 - 3 - | 2 - 4 3 2 - - - | 5 - 6 5 3 - 5 - | 6 - 8 9 8 - - - | 9 8 6 8 5 - 3 - | 2 3 4 2 1 - - -')
B = line('8 - 8 9 10 - 9 8 | 9 - 8 6 8 - - - | 6 - 6 8 9 - 8 6 | 5 6 5 3 5 - - - | 8 - 8 9 10 - 12 10 | 9 - 10 9 8 - 6 - | 5 6 8 6 5 3 2 3 | 4 3 2 - 1 - - -')
CH = dict(D=(1, 3, 5), G=(4, 6, 8), A=(5, 7, 9), b=(6, 8, 10), e=(2, 4, 6))
CA, CB = 'D G e A D b G D'.split(), 'D G b D D G D D'.split()

def song(bpm, joyful):
    e8 = 30 / bpm; rng = np.random.default_rng(5); T = {}                           # T[channel] = [(time, len, note, vel, grace)]
    def put(ch, bar, i, ln, n, v, grace=None): T.setdefault(ch, []).append(((bar * 8 + i) * e8 + rng.normal(0, .006), ln * e8 * .96, n, int(np.clip(v + rng.normal(0, 4), 1, 120)), grace))
    form = [(2, A, CA, 'flute'), (10, B, CB, 'reed'), (18, A, CA, 'both')]; bars = 26
    for start, mel, ch, who in form:
        for i, d, ln in mel:
            up = note(d + 1) if ln >= 2 and i % 8 == 0 else None               # a small touch from above, as a flute player does
            if who in ('flute', 'both'): put('flute', start, i, ln, note(d), 88 if i % 8 == 0 else 78, up)
            if who == 'reed': put('reed' if joyful else 'flute', start, i, ln, note(d), 74, None)
            if who != 'flute' or not joyful: put('santoor', start, i, 1, note(d) + 12, 66);
            if who == 'both' and ln >= 2: put('santoor', start, i + 1, 1, note(d) + 12, 48)
        for b, c in enumerate(ch):
            c = CH[c]
            for k, p in enumerate((0, 1, 2, 1, 0, 2, 1, 2)): put('sitar', start + b, k, 1.6, note(c[p]) + (12 if k in (2, 5) else 0), 58 if k % 4 == 0 else 44)
            for p in c: put('pad', start + b, 0, 8, note(p), 40)
            for k, q in ((0, 0), (3, 2), (4, 0), (6, 2)) if joyful else ((0, 0), (4, 2)): put('bass', start + b, k, 1.4, note(c[q]) - 24, 78 if k == 0 else 62)
    for b in range(2):                                                              # two bars of welcome: santoor rising over the drone
        for k, d in enumerate((1, 3, 5, 8, 10, 8, 5, 3) if b == 0 else (4, 6, 8, 11, 5, 7, 9, 12)): put('santoor', b, k, 1, note(d) + 12, 62 + k)
        put('bass', b, 0, 3, note(1 if b == 0 else 4) - 24, 70)
    return T, bars * 8 * e8, e8, bars

PROG = dict(flute=73, reed=111, santoor=15, sitar=104, pad=20, bass=32)
def play(name, ev, total, tag):
    m = mido.MidiFile(ticks_per_beat=960); t = mido.MidiTrack(); m.tracks.append(t); t.append(mido.MetaMessage('set_tempo', tempo=500000)); t.append(mido.Message('program_change', program=PROG[name])); L = []
    if name in ('flute', 'reed'): L += [(0, mido.Message('control_change', control=1, value=26))]
    for s, ln, n, v, g in ev:
        s = max(0, s)
        if g is not None: L += [(s, mido.Message('note_on', note=g, velocity=int(v * .7))), (s + .05, mido.Message('note_off', note=g))]; s += .045; ln -= .045
        L += [(s, mido.Message('note_on', note=n, velocity=v)), (s + ln, mido.Message('note_off', note=n))]
    L.sort(key=lambda q: (q[0], q[1].type != 'note_off')); last = 0
    for s, q in L: k = int(s * 1920); t.append(q.copy(time=max(0, k - last))); last = max(last, k)
    f = f'{OUT}/{tag}_{name}'; m.save(f + '.mid'); subprocess.run(['fluidsynth', '-ni', '-g', '0.6', '-R', '0', '-C', '0', '-r', str(SR), '-F', f + '.wav', SF, f + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    x = np.frombuffer(subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', f + '.wav', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']), np.float32).reshape(-1, 2).astype(np.float64)
    y = np.zeros((int((total + 5) * SR), 2)); k = min(len(x), len(y)); y[:k] = x[:k]; return y

def drum(kind, v, rng):
    n = int(SR * dict(ge=.42, na=.20, ka=.09, bell=.16, clap=.16, manjira=.7)[kind]); t = np.arange(n) / SR; z = rng.normal(0, 1, n)
    band = lambda lo, hi: sosfilt(butter(2, (lo, hi), 'bandpass', fs=SR, output='sos'), z)
    if kind == 'ge': f = 88 + 46 * np.exp(-t * 16) + 9 * np.sin(t * 17) * np.exp(-t * 5); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8.5) + .10 * band(300, 1400) * np.exp(-t * 90)
    elif kind == 'na': y = sum(a * np.sin(2 * np.pi * 312 * r * t + r) * np.exp(-t * d) for r, a, d in ((1, .7, 24), (1.52, .5, 28), (2.03, .42, 32), (2.96, .22, 45))) + .22 * band(1200, 5200) * np.exp(-t * 120)
    elif kind == 'ka': y = .5 * band(500, 2600) * np.exp(-t * 70) + .3 * np.sin(2 * np.pi * 205 * t) * np.exp(-t * 55)
    elif kind == 'bell': y = sum(np.sin(2 * np.pi * f * t + f) * np.exp(-t * 34) for f in (5230, 6120, 7350, 8410)) * .16
    elif kind == 'manjira': y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((2790, .3, 6), (2806, .3, 6), (5480, .16, 10), (8120, .08, 16)))
    else: y = .55 * band(900, 3400) * (np.exp(-t * 60) + .5 * np.exp(-np.maximum(t - .011, 0) * 60) * (t > .011) + .4 * np.exp(-np.maximum(t - .023, 0) * 45) * (t > .023))
    return y * v * np.minimum(1, t * 900 + .02)

def groove(total, e8, bars, joyful):
    y = np.zeros((int((total + 5) * SR), 2)); rng = np.random.default_rng(9)
    pan = dict(ge=-.12, na=.14, ka=.14, bell=.45, manjira=-.45, clap=.25)
    def hit(k, bar, i, v):
        a = max(0, int(((bar * 8 + i) * e8 + rng.normal(0, .004)) * SR)); d = drum(k, v * rng.uniform(.88, 1.08), rng); p = pan[k]; y[a:a + len(d), 0] += d * (1 - p) * .8; y[a:a + len(d), 1] += d * (1 + p) * .8
    for b in range(bars):
        if joyful:                                                                  # keherwa: dha ge na ti na ke dhi na
            soft = .55 if b < 2 else 1
            for i, k, v in ((0, 'ge', .95), (0, 'na', .55), (1, 'ge', .42), (2, 'na', .62), (3, 'ka', .36), (4, 'na', .5), (5, 'ka', .32), (6, 'ge', .78), (6, 'na', .5), (7, 'na', .46)): hit(k, b, i, v * soft)
            if b % 4 == 3: [hit('na', b, i, .34) for i in (5.5, 6.5, 7.5)]
            if b >= 2: [hit('bell', b, i, .20 if i % 2 else .32) for i in range(8)]
            if b >= 10: [hit('clap', b, i, .30) for i in (2, 6)]
            hit('manjira', b, 0, .20); hit('manjira', b, 4, .12)
        elif b >= 2:
            for i, k, v in ((0, 'ge', .62), (2, 'na', .30), (4, 'na', .24), (6, 'ge', .44), (6, 'na', .24), (7, 'na', .16)): hit(k, b, i, v)
            hit('manjira', b, 0, .22)
    return y

def hall(sec, seed):
    rng = np.random.default_rng(seed); n = int(SR * sec); t = np.arange(n) / SR; h = rng.normal(0, 1, (n, 2)) * np.exp(-t * 6.9 / sec)[:, None]; h[:int(.014 * SR)] = 0
    h = sosfilt(butter(1, (220, 5200), 'bandpass', fs=SR, output='sos'), h, axis=0); return h / np.sqrt((h ** 2).sum(0))

for tag, bpm, joyful in (('wedding', 104, True), ('gentle', 80, False)):
    T, total, e8, bars = song(bpm, joyful); N = int(total * SR); P = {k: play(k, v, total, tag) for k, v in T.items()}; P['drum'] = groove(total, e8, bars, joyful)
    if 'reed' in P: P['reed'] = sosfilt(butter(1, 2600, 'low', fs=SR, output='sos'), P['reed'], axis=0)          # the shehnai kept sweet, never sharp
    lvl = dict(flute=.105, reed=.062, santoor=.070, sitar=.050, pad=.022, bass=.060, drum=.085) if joyful else dict(flute=.10, santoor=.055, sitar=.045, pad=.030, bass=.045, drum=.042)
    pan = dict(flute=.05, reed=-.08, santoor=-.35, sitar=.38, pad=0, bass=0, drum=0); wet = dict(flute=.30, reed=.34, santoor=.26, sitar=.20, pad=.3, bass=.03, drum=.10); dry = np.zeros((int((total + 5) * SR), 2)); send = dry * 0
    for k, x in P.items():
        loud = np.sqrt((x[np.abs(x).max(1) > 1e-4] ** 2).mean()); x = x / loud * lvl[k]; x = x * [1 - pan[k] * .7, 1 + pan[k] * .7]; dry += x; send += x * wet[k]
    y = dry + fftconvolve(send, hall(2.0 if joyful else 2.8, 3), axes=0)[:len(dry)]; loop = y[:N].copy(); tail = y[N:]; loop[:len(tail)] += tail   # what rings on past the end returns at the start: no seam
    loop = sosfilt(butter(2, 38, 'high', fs=SR, output='sos'), np.concatenate([loop[-SR:], loop]), axis=0)[SR:]; pk = np.abs(loop).max(); loop = np.tanh(loop / pk * 1.25) / np.tanh(1.25) * .7
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', f'{OUT}/{tag}.wav'], input=loop.astype(np.float32).tobytes(), check=True); print(tag, round(total, 2), 's', {k: round(float(np.sqrt((v ** 2).mean())), 4) for k, v in P.items()})
