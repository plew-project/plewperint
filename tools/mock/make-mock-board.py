"""Builds two mock study boards (old-school and new-wave) from synthetic speech.

    python tools/mock/make-mock-board.py

Needs Windows (for the speech voices), Python 3 with numpy and Pillow.
Writes static/mock/old-school/ and static/mock/new-wave/. Everything in them is fake:
two Windows voices stand in for four speakers, and the pitch pictures are drawn from
the synthetic recordings. The design (sentences, speakers, which board gets which
recordings) follows the TAI abstract.
"""
import json, random, subprocess, tempfile, wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'static' / 'mock'
SR = 16000
HOP = 0.01

SENTENCES = {
    'D1': 'The north wind and the sun',
    'T1': 'A traveler came along wrapped in a warm cloak',
    'T2': 'And at last the north wind gave up the attempt',  # not given in the abstract
    'T3': 'Then the north wind blew as hard as he could',
}
# Word (index) that gets the high accent, words lowered, and the final punctuation.
# Speakers in the same pair differ in melody, not in voice.
STYLE = {
    'S1': {'voice': 'Microsoft Zira Desktop',  'high': 'first', 'end': '.'},
    'S2': {'voice': 'Microsoft Zira Desktop',  'high': 'last',  'end': '?'},
    'S3': {'voice': 'Microsoft David Desktop', 'high': 'first', 'end': '?'},
    'S4': {'voice': 'Microsoft David Desktop', 'high': 'last',  'end': '.'},
}
FUNCTION_WORDS = {'the', 'a', 'and', 'at', 'in', 'up', 'as', 'he', 'then', 'came'}
BOARDS = {
    'old-school': [('S1', 'D1'), ('S1', 'T1'), ('S2', 'D1'), ('S2', 'T1'),
                   ('S3', 'T2'), ('S3', 'T3'), ('S4', 'T2'), ('S4', 'T3')],
    'new-wave':   [('S1', 'T2'), ('S1', 'T3'), ('S2', 'T2'), ('S2', 'T3'),
                   ('S3', 'D1'), ('S3', 'T1'), ('S4', 'D1'), ('S4', 'T1')],
}

BOARD_W, BOARD_H = 1500, 960
CELL_W, CELL_H = 500, 320
OUTER_CELLS = [(c, r) for r in range(3) for c in range(3) if (c, r) != (1, 1)]
F0_LO, F0_HI = 75, 350


def font(size, bold=False):
    for name in (('arialbd.ttf' if bold else 'arial.ttf'), 'segoeui.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def ssml(speaker, sid):
    words = SENTENCES[sid].split()
    content = [i for i, w in enumerate(words) if w.lower() not in FUNCTION_WORDS]
    style = STYLE[speaker]
    # Named levels such as "x-high" barely move the male voice; percentages do.
    if style['high'] == 'first':
        high, low = words[:content[0] + 1], words[content[0] + 1:]
        text = f'<prosody pitch="+60%">{" ".join(high)}</prosody> <prosody pitch="-15%">{" ".join(low)}</prosody>'
    else:
        low, high = words[:content[-1]], words[content[-1]:]
        text = f'<prosody pitch="-15%">{" ".join(low)}</prosody> <prosody pitch="+60%">{" ".join(high)}</prosody>'
    return ('<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">'
            + text + style['end'] + '</speak>')


def synthesise(items, work):
    jobs = [{'voice': STYLE[s]['voice'], 'ssml': ssml(s, t), 'out': str(work / f'{s}_{t}')}
            for s, t in items]
    jf = work / 'jobs.json'
    jf.write_text(json.dumps(jobs), encoding='utf-8')
    subprocess.run(['powershell', '-ExecutionPolicy', 'Bypass', '-File',
                    str(ROOT / 'tools' / 'mock' / 'synth.ps1'), '-JobsFile', str(jf)],
                   check=True, stdout=subprocess.DEVNULL)


def read_wav(path):
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768


def write_wav(path, x):
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def trim(x, words):
    """Cut leading and trailing silence; shift word times to match."""
    env = np.abs(x) > 0.01
    idx = np.flatnonzero(env)
    a, b = max(0, idx[0] - int(0.05 * SR)), min(len(x), idx[-1] + int(0.1 * SR))
    shifted = [{'text': w['text'].strip('.?,'), 't': max(0, w['ms'] / 1000 - a / SR)} for w in words]
    return x[a:b], shifted


def analyse(x):
    """Per 10 ms frame: F0 (0 if unvoiced), periodicity 0..1, intensity 0..1."""
    hop, win = int(SR * HOP), int(SR * 0.04)
    lo, hi = int(SR / F0_HI), int(SR / F0_LO)
    f0, per, rms = [], [], []
    for i in range(0, len(x) - win, hop):
        s = x[i:i + win] - x[i:i + win].mean()
        e = np.sqrt((s ** 2).mean())
        rms.append(e)
        if e < 0.005:
            f0.append(0); per.append(0); continue
        ac = np.correlate(s, s, 'full')[win - 1:]
        ac /= ac[0]
        seg = ac[lo:hi]
        k = int(np.argmax(seg))
        # prefer the shortest lag that is nearly as strong (avoids octave-down errors)
        cands = np.flatnonzero(seg > 0.9 * seg[k])
        k = lo + int(cands[0]) if len(cands) else lo + k
        strength = max(0.0, ac[k])
        f0.append(SR / k if strength > 0.5 else 0)
        per.append(strength if strength > 0.5 else 0)
    rms = np.array(rms)
    inten = np.clip(20 * np.log10(rms / rms.max() + 1e-6) / 40 + 1, 0, 1)
    return np.array(f0), np.array(per), inten


def hum(f0, per, inten, n):
    """A hummed version: a soft buzz that follows the pitch line, silent where unvoiced."""
    t_frames = np.arange(len(f0)) * HOP
    t = np.arange(n) / SR
    voiced = f0 > 0
    f = np.interp(t, t_frames[voiced], f0[voiced]) if voiced.any() else np.zeros(n)
    amp = np.interp(t, t_frames, (per * inten) ** 1.5)
    amp = np.convolve(amp, np.ones(160) / 160, 'same')
    phase = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(h * phase) / h ** 1.6 for h in range(1, 6))
    return 0.35 * amp * y


def spectrogram(x):
    win = int(SR * 0.005)
    hop = int(SR * HOP)
    frames = [x[i:i + win] * np.hanning(win) for i in range(0, len(x) - win, hop)]
    spec = np.abs(np.fft.rfft(np.array(frames), n=512, axis=1))
    db = 20 * np.log10(spec + 1e-6)
    db = np.clip((db - (db.max() - 50)) / 50, 0, 1)
    return db[:, :int(5000 / (SR / 512))]  # 0-5 kHz


def word_spans(words, dur):
    spans = []
    for i, w in enumerate(words):
        end = words[i + 1]['t'] if i + 1 < len(words) else dur
        spans.append((w['text'], w['t'], end))
    return spans


def draw_old_school(x, f0, words, w, h):
    """Speckled spectrogram, F0 dots, Hz axis, word tier underneath. No audio."""
    img = Image.new('RGB', (w, h), 'white')
    d = ImageDraw.Draw(img)
    left, tier = 38, 34
    pw, ph = w - left - 6, h - tier - 6
    sg = spectrogram(x)
    sg_img = Image.fromarray((255 * (1 - 0.8 * sg.T[::-1])).astype(np.uint8), 'L')
    img.paste(sg_img.resize((pw, ph)).convert('RGB'), (left, 6))
    dur = len(x) / SR
    ypos = lambda f: 6 + ph * (1 - (f - F0_LO) / (F0_HI - F0_LO))
    for i, f in enumerate(f0):
        if F0_LO <= f <= F0_HI:
            px, py = left + pw * i * HOP / dur, ypos(f)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill='#1f4fd8')
    small = font(11)
    for f in (100, 200, 300):
        py = ypos(f)
        d.line([left - 4, py, left, py], fill='black')
        d.text((left - 6, py), str(f), fill='black', font=small, anchor='rm')
    d.text((4, 6), 'Hz', fill='black', font=small)
    d.rectangle([left, 6, left + pw, 6 + ph], outline='black')
    ty = 6 + ph
    d.rectangle([left, ty, left + pw, ty + tier - 4], outline='black')
    f = font(13)
    for text, a, b in word_spans(words, dur):
        xa, xb = left + pw * a / dur, left + pw * b / dur
        d.line([xa, ty, xa, ty + tier - 4], fill='black')
        d.text(((xa + xb) / 2, ty + (tier - 4) / 2), text, fill='black', font=f, anchor='mm')
    return img


def draw_new_wave(f0, per, inten, words, dur, w, h):
    """Periogram: the pitch line drawn darker where the voice is strong and periodic;
    the words ride on the line."""
    img = Image.new('RGB', (w, h), 'white')
    d = ImageDraw.Draw(img)
    pad = 10
    pw, ph = w - 2 * pad, h - 2 * pad - 10
    st = lambda f: 12 * np.log2(f / F0_LO)
    top = st(F0_HI)
    ypos = lambda f: pad + 14 + (ph - 14) * (1 - st(f) / top)
    xpos = lambda t: pad + pw * t / dur
    strength = per * inten
    for i in range(len(f0) - 1):
        if f0[i] > 0 and f0[i + 1] > 0:
            g = int(190 - 180 * strength[i])
            rad = 3 + 6 * strength[i]
            for k in range(4):
                tx = xpos((i + k / 4) * HOP)
                ty = ypos(f0[i] + (f0[i + 1] - f0[i]) * k / 4)
                d.ellipse([tx - rad, ty - rad, tx + rad, ty + rad], fill=(g, g, g))
    voiced = np.flatnonzero(f0 > 0)
    f = font(14, bold=True)
    prev_right = -1e9
    for text, a, b in word_spans(words, dur):
        mid = (a + b) / 2
        frames = voiced[(voiced * HOP >= a) & (voiced * HOP <= b)]
        if not len(frames):
            frames = voiced[[np.argmin(np.abs(voiced * HOP - mid))]]
        fy = ypos(np.median(f0[frames]))
        half = d.textlength(text, font=f) / 2
        cx = max(xpos(mid), prev_right + half + 3)
        d.text((cx, fy - 20), text, fill='#b8360c', font=f, anchor='mm')
        prev_right = cx + half
    return img


def build_board(kind, items, data, rng):
    folder = OUT / kind
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.iterdir():
        old.unlink()
    board = Image.new('RGB', (BOARD_W, BOARD_H), '#f1f3f5')
    d = ImageDraw.Draw(board)
    cells = OUTER_CELLS[:]
    rng.shuffle(cells)
    badge = font(18, bold=True)
    rows = []
    pictures = {}
    for n, ((spk, sid), (c, r)) in enumerate(zip(items, cells), start=1):
        x, f0, per, inten, words = data[(spk, sid)]
        pw, ph = CELL_W - 24, CELL_H - 24
        pic = (draw_old_school(x, f0, words, pw, ph) if kind == 'old-school'
               else draw_new_wave(f0, per, inten, words, len(x) / SR, pw, ph))
        ox, oy = c * CELL_W + 12, r * CELL_H + 12
        board.paste(pic, (ox, oy))
        d.rectangle([ox - 1, oy - 1, ox + pw, oy + ph], outline='#495057', width=2)
        d.ellipse([ox - 10, oy - 10, ox + 18, oy + 18], fill='#343a40')
        d.text((ox + 4, oy + 4), str(n), fill='white', font=badge, anchor='mm')
        pictures[(spk, sid)] = (n, c, r)
        if kind == 'new-wave':
            name = f'hum-{n}.wav'
            write_wav(folder / name, hum(f0, per, inten, len(x)))
            rows.append({'ID': f'hum {n}', 'kind': 'hum',
                         'x': c * CELL_W + CELL_W - 40, 'y': r * CELL_H + 40,
                         'desc::speaker': spk, 'desc::sentence': sid,
                         'desc::correct_picture': n, 'med::audio': name, 'lock::locked': 'TRUE'})
    # the middle cell is where the recordings start
    mx, my = CELL_W, CELL_H
    d.rounded_rectangle([mx + 20, my + 20, mx + CELL_W - 20, my + CELL_H - 20],
                        radius=18, outline='#adb5bd', width=2, fill='#e9ecef')
    d.text((mx + CELL_W / 2, my + 44), 'Recordings', fill='#868e96', font=font(16), anchor='mm')
    order = items[:]
    rng.shuffle(order)
    letters = 'ABCDEFGH'
    for i, (spk, sid) in enumerate(order):
        name = f'rec-{letters[i]}.wav'
        write_wav(folder / name, data[(spk, sid)][0])
        rows.append({'ID': letters[i], 'kind': 'recording',
                     'x': mx + 92 + (i % 4) * 105, 'y': my + 125 + (i // 4) * 105,
                     'desc::speaker': spk, 'desc::sentence': sid,
                     'desc::correct_picture': pictures[(spk, sid)][0],
                     'med::audio': name, 'lock::locked': ''})
    rows.sort(key=lambda r: (r['kind'] != 'recording', str(r['ID'])))
    png = f'{kind}-board.png'
    board.save(folder / png)
    (folder / f'{png}.calib.txt').write_text(
        f'# plew-map calibration for {png}\n# size: {BOARD_W}x{BOARD_H} px\n'
        f'L (left):  0\nR (right): {BOARD_W}\nT (top):   0\nB (bottom): {BOARD_H}\nMercator Y: OFF\n')
    headers = list(rows[0].keys())
    csv = f'{kind}.csv'
    lines = [','.join(headers)] + [','.join(str(r[h]) for h in headers) for r in rows]
    (folder / csv).write_text('\n'.join(lines) + '\n', encoding='utf-8')
    files = [csv, png, f'{png}.calib.txt'] + sorted(r['med::audio'] for r in rows)
    (folder / 'manifest.json').write_text(json.dumps({'files': files}, indent=2) + '\n')
    (folder / f'plew-setup-{kind}.json').write_text(json.dumps(setup(kind, headers), indent=2,
                                                               ensure_ascii=False) + '\n',
                                                               encoding='utf-8')


def setup(kind, headers):
    old = kind == 'old-school'
    return {
        'version': 1, 'locX': 'x', 'locY': 'y', 'mercator': False,
        'calib': {'mode': 'edges', 'mercator': False, 'locX': 'x', 'locY': 'y',
                  'L': 0, 'R': BOARD_W, 'T': 0, 'B': BOARD_H},
        'enc': {
            'color': {'col': 'kind', 'type': 'categorical', 'ramp': 'viridis',
                      'catColors': {'recording': '#e8590c', 'hum': '#1c7ed6'}},
            'size': {'col': '', 'type': 'categorical', 'minPx': 4, 'maxPx': 16, 'catSizes': {}},
            'shape': {'col': 'kind', 'catShapes': {'recording': 'square', 'hum': 'circle'}},
        },
        'filters': {'kind': {'recording': True, 'hum': True} if not old else {'recording': True}},
        'speakerFilter': {'multiOnly': False, 'selected': []},
        'display': {'baseSize': '16', 'opacity': '1', 'stroke': True, 'zoomScale': False,
                    'ring': False, 'grat': False, 'jitter': False, 'drag': False,
                    'addPoint': False, 'mapLegend': False},
        'roleOverrides': {}, 'columnVisibility': {h: True for h in headers},
        'columnRecordOrder': headers, 'activeBasemapId': None,
        'labels': {'title': 'MOCK · ' + ('Old-school pictures' if old else 'New-wave pictures'),
                   'xAxis': '', 'yAxis': '', 'mode': 'attached'},
        'instructions': (
            'Click an orange square to hear a recording. Drag each square onto the picture '
            'it belongs to. Press Finish when you are done.' if old else
            'Click an orange square to hear a recording. Click a blue circle to hear the hum of '
            'its picture. Drag each square onto the picture it belongs to. Press Finish when you are done.'),
    }


def main():
    rng = random.Random(7)
    items = sorted({i for b in BOARDS.values() for i in b})
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        synthesise(items, work)
        data = {}
        for s, t in items:
            words = json.loads((work / f'{s}_{t}.words.json').read_text(encoding='utf-8-sig'))
            x, words = trim(read_wav(work / f'{s}_{t}.wav'), words)
            f0, per, inten = analyse(x)
            data[(s, t)] = (x, f0, per, inten, words)
    for kind, board_items in BOARDS.items():
        build_board(kind, board_items, data, rng)
        print('wrote', OUT / kind)


if __name__ == '__main__':
    main()
