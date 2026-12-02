"""1080 Avalanche Korean patch build.
python build.py [--iso]   -> work/patch/ tree (+ ISO "1080 Avalanche (Korean).iso" next to original)"""
import hashlib
import os, sys, re, glob, importlib.util, struct
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tpl, tplmod, geotext, atlas, fontpatch, isobuild
from dol import Dol

ROOT = os.path.dirname(os.path.dirname(HERE))
W = os.path.join(ROOT, 'work')
TR = os.path.join(ROOT, 'trans') if os.path.isdir(os.path.join(ROOT, 'trans')) else os.path.join(W, 'trans')
ORIG = os.path.join(W, 'orig', 'P-GTEE')
DATA = os.path.join(ORIG, 'files', '1080Data')
OUT = os.path.join(W, 'patch')
FONT_HEAVY = os.path.join(ROOT, 'NanumSquareNeo-eHv.ttf')
LANG_RE = re.compile(r'(French|German|Italian|Japan|Spanish|PALEnglish|_french|_german|_italian|_japan|_spanish)')


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(TR, name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def outpath(rel):
    p = os.path.join(OUT, rel); os.makedirs(os.path.dirname(p), exist_ok=True); return p


# ---------- overrides: files already modified by an earlier step in this run
CACHE = {}


def getfile(rel):
    if rel not in CACHE:
        CACHE[rel] = bytearray(open(os.path.join(ORIG, rel), 'rb').read())
    return CACHE[rel]


def putfile(rel, data):
    CACHE[rel] = bytearray(data)


# ---------- atlas detection
_REF = None


def _feat(img):
    a = np.asarray(img.convert('LA').resize((64, 64)), dtype=float)
    v = a[..., 0] * a[..., 1] / 255; v = v - v.mean(); n = np.linalg.norm(v)
    return v / n if n else v


def find_atlas(d):
    global _REF
    if _REF is None:
        _REF = _feat(tplmod.get(bytes(getfile('files/1080Data/UI/ui.tpl')), 30))
    best = None
    for i, t in enumerate(tpl.tpl_images(d)):
        if t['w'] != t['h'] or t['fmt'] != 1 or t['w'] < 256:
            continue
        c = float((_feat(tpl.decode(d, t)) * _REF).sum())
        if c > 0.8 and (best is None or c > best[0]):
            best = (c, i)
    return best[1] if best else None


# 여러 아틀라스에서 같은 코드(0x80~)를 가져야 하는 글자: main.dol 문자열용
HANGUL = re.compile(r'[가-힣]')
PIN_FILES = set()
# main.dol 문자열이 실행 중 geo 텍스트로 복사됨 -> 모든 아틀라스에서 같은 글자 코드를 쓰도록 공통 접두 글자셋
DOL_STRINGS = {  # 주소: (원문 길이, 원문 SHA-1 앞 12자, 한국어)
    0x801fbc38: (8, '4a0efb35b3cf', '매치 %d'),
    0x801fbc28: (15, '982b119fbce6', '파이널 챌린지'),
    0x801fb45c: (14, '5c92bdb303a3', '게이트 챌린지'),
    0x801fb46c: (10, 'c4341f3e6f9a', '타임 트라이얼'),
    0x801fb478: (12, 'edc22d242f0d', '트릭 어택'),
    0x801add58: (16, '57868ed50cdd', '캐릭터 변경'),
    0x801add6c: (12, '2181867f0cff', '보드 변경'),
    0x801add7c: (13, '256402aaf20d', '코스 변경'),
    0x801add8c: (8, '2e02623966f9', '계속하기'),
    0x801b3524: (8, '2e02623966f9', '계속하기'),
    0x801b3530: (9, '98b814231c7e', '계속하기'),
    0x801b353c: (9, '705a1ff5406c', '계속하기'),
    0x801b3548: (9, 'e5d64224253d', '계속하기'),
    0x801b3584: (13, '256402aaf20d', '코스 변경'),
    0x801b3594: (16, '57868ed50cdd', '캐릭터 변경'),
    0x801b35a8: (12, '2181867f0cff', '보드 변경'),
    0x801b35c4: (11, 'b217bcab9854', '리플레이 보기'),
    0x801b35d0: (11, 'ddab0f493b2e', '리플레이 저장'),
    0x801b3bb4: (9, '758da7453531', '메인 메뉴'),
    0x801b3b0c: (24, '41b13aaba492', '%s 모드 해금!'),
    0x801b3b34: (17, '95e554210c75', '%s 챌린지 패스'),
    0x801b3b94: (18, '750bf2315c7f', '%s 파이널 챌린지'),
    0x801b3bf0: (12, 'a525f885e521', '실격'),
    0x801b40c8: (12, 'a525f885e521', '실격'),
}
PIN = sorted(set(''.join(HANGUL.findall(''.join(v[-1] for v in DOL_STRINGS.values()))))) + [' ']
CMAPS = {}
ATLAS_OVERRIDE = {'files/1080Data/Misc/hud.tpl': 18}


# ---------- step 1: geo static text + per-file atlas
def step_geo():
    G = load('geo_ko')
    report = []
    for p in sorted(glob.glob(os.path.join(DATA, '**', '*.geo'), recursive=True)):
        rel = os.path.relpath(p, ORIG).replace(os.sep, '/')
        if LANG_RE.search(os.path.basename(p)) or '/objs/' in rel or '/Player/' in rel or 'LevelData' in rel:
            continue
        g = getfile(rel)
        changes = []
        for off, name, text in geotext.records(g):
            nm = name.strip('\xff')
            if nm in G.SKIPNAME:
                continue
            key = ' '.join(text.decode('latin1').strip().lower().split())
            hk = 'h:' + hashlib.sha1(key.encode('latin1')).hexdigest()[:12]
            if hk in G.T or any(k == hk for (_, k) in G.BYNAME) or any(k == hk for (_, k) in getattr(G, 'BYFILE', {})):
                key = hk  # 공개 저장소용 번역표(원문 대신 해시 키)
            bf = [v for (fs, k), v in getattr(G, 'BYFILE', {}).items() if fs in rel and k == key]
            if bf:
                changes.append((off, bf[0]))
            elif (nm, key) in G.BYNAME:
                changes.append((off, G.BYNAME[(nm, key)]))
            elif key in G.T:
                changes.append((off, G.T[key]))
        if not changes:
            continue
        tplrel = None
        for c in glob.glob(os.path.join(os.path.dirname(p), '*')):
            if os.path.splitext(os.path.basename(c))[0].lower() == os.path.splitext(os.path.basename(p))[0].lower() and c.lower().endswith('.tpl'):
                tplrel = os.path.relpath(c, ORIG).replace(os.sep, '/')
        if not tplrel:
            report.append('no tpl for ' + rel); continue
        td = getfile(tplrel)
        ai = ATLAS_OVERRIDE.get(tplrel)
        if ai is None:
            ai = find_atlas(bytes(td))
        if ai is None:
            report.append('no atlas in ' + tplrel); continue
        # 한글이 든 문구의 공백은 좁은 공백으로
        changes = [(o, k.replace(' ', ' ') if HANGUL.search(k) else k) for o, k in changes]
        used = set(''.join(HANGUL.findall(''.join(k for _, k in changes))))
        if any(' ' in k for _, k in changes):
            used.add(' ')
        chars = list(PIN) + sorted(used - set(PIN)) if '/UI/' in rel else sorted(used)
        if len(chars) > 128:
            raise SystemExit('too many chars in %s: %d' % (rel, len(chars)))
        cmap = {c: 0x80 + i for i, c in enumerate(chars)}
        CMAPS[rel] = cmap
        for off, ko in changes:
            geotext.set_text(g, off, atlas.encode(ko, cmap))
        src = tplmod.get(bytes(td), ai)
        rows = 16 if len(chars) <= 32 else 32
        cell = int((src.width * src.height / (8 * rows)) ** 0.5)
        fmt = tpl.tpl_images(bytes(td))[ai]['fmt']
        if fmt == 3:  # IA8: 알파 = 글자
            srcL = src.split()[3]
            at = atlas.make(srcL, ''.join(chars), FONT_HEAVY, cell=cell, rows=rows)
            rgba = Image.merge('RGBA', (Image.new('L', at.size, 0),) * 3 + (at,))
        else:
            at = atlas.make(src, ''.join(chars), FONT_HEAVY, cell=cell, rows=rows)
            rgba = at.convert('RGBA')
        putfile(tplrel, tplmod.replace(bytes(td), ai, rgba, 8 * cell, rows * cell))
        putfile(rel, g)
        report.append('%s: %d texts, %d glyphs, atlas %s#%d cell %d rows %d' % (rel, len(changes), len(chars), tplrel, ai, cell, rows))
    return report


# ---------- step 2: main.dol
def step_dol():
    D = Dol(os.path.join(ORIG, 'sys', 'main.dol'))
    fontpatch.apply(D)
    pmap = {c: 0x80 + i for i, c in enumerate(PIN)}
    for addr, v in DOL_STRINGS.items():
        o = D.a2o(addr)
        if len(v) == 3:  # (원문 길이, 원문 SHA-1 앞 12자, 한국어) - 공개 저장소용
            n, h, ko = v
            assert hashlib.sha1(bytes(D.d[o:o + n])).hexdigest()[:12] == h and D.d[o + n] == 0, hex(addr)
        else:
            en, ko = v; n = len(en)
            assert bytes(D.d[o:o + n + 1]) == en.encode() + b'\0', hex(addr)
        ko = ko.replace(' ', ' ')
        kb = atlas.encode(ko, pmap)
        assert len(kb) <= n
        D.d[o:o + n + 1] = kb + bytes(n + 1 - len(kb))
    putfile('sys/main.dol', D.d)


def step_lvl():
    """수정한 파일이 LVL 묶음 안에 그대로 들어 있으면 같은 크기의 새 데이터로 교체"""
    mods = [(rel, open(os.path.join(ORIG, rel), 'rb').read(), bytes(data)) for rel, data in list(CACHE.items())
            if rel.startswith('files/') and not rel.endswith('.LVL')]
    mods = [(r, o, n) for r, o, n in mods if o != n]
    # 이미지 단위(같은 크기) 변경분도 추가: 원본 텍스처 데이터 -> 새 데이터
    extra = []
    for r, o, n in mods:
        if not r.endswith('.tpl') or len(o) != len(n):
            continue
        io, inn = tpl.tpl_images(o), tpl.tpl_images(n)
        for k, (a1, b1) in enumerate(zip(io, inn)):
            if (a1['w'], a1['h'], a1['fmt'], a1['data']) != (b1['w'], b1['h'], b1['fmt'], b1['data']):
                continue
            ln = tplmod.datasize(a1['w'], a1['h'], a1['fmt'])
            ob, nb = o[a1['data']:a1['data'] + ln], n[b1['data']:b1['data'] + ln]
            if ob != nb and ln >= 512:
                extra.append(('%s#%d' % (r, k), ob, nb))
    mods = mods + extra
    rep = []
    for p in glob.glob(os.path.join(DATA, 'LevelData_LVL', '**', '*.LVL'), recursive=True):
        rel = os.path.relpath(p, ORIG).replace(os.sep, '/')
        d = None
        for r, o, n in mods:
            if len(o) != len(n):
                continue
            blob = d if d is not None else open(p, 'rb').read()
            i = blob.find(o)
            if i < 0:
                continue
            if d is None:
                d = bytearray(blob)
            while i >= 0:
                d[i:i + len(n)] = n
                rep.append('%s <- %s @%x' % (rel, r, i))
                i = bytes(d).find(o, i + 1)
        if d is not None:
            putfile(rel, d)
    return rep


def step_video():
    import thp
    spec = importlib.util.spec_from_file_location('video', os.path.join(TR, 'video.py'))
    V = importlib.util.module_from_spec(spec); spec.loader.exec_module(V)
    for name in V.VIDEOS:
        dst = outpath('files/' + name)
        n = thp.patch_frames(os.path.join(ORIG, 'files', name), dst, V.frame_fn(name))
        print('video', name, n, 'frames')


def write_all():
    for rel, data in CACHE.items():
        if bytes(data) != open(os.path.join(ORIG, rel), 'rb').read():
            open(outpath(rel), 'wb').write(data)


if __name__ == '__main__':
    import shutil
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    for line in step_geo():
        print(line)
    step_dol()
    try:
        import images
        images.run(getfile, putfile)
    except ImportError:
        pass
    for line in step_lvl():
        print(line)
    write_all()
    if '--novideo' not in sys.argv:
        step_video()
    if '--iso' in sys.argv:
        dst = os.path.join(ROOT, '1080 Avalanche (Korean).iso')
        isobuild.build(os.path.join(W, 'original.iso'), dst, OUT)
        print('ISO ->', dst)
