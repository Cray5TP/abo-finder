"""Regenerate assets/before-after.png by running the tool on its own synthetic input.

    python analysis/before_after.py
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

BG, PANEL, FG, DIM = (22, 24, 29), (13, 17, 23), (201, 209, 217), (125, 133, 144)
RED, GREEN, AMBER = (255, 123, 114), (126, 231, 135), (240, 190, 90)
KO = "--ko" in sys.argv  # Korean twin: python analysis/before_after.py --ko  ->  before-after.ko.png
W, M, PW = 1600, 20, 770  # image width, margin, panel width


def font(size, mono=True, extra=None):
    if KO and not mono:
        extra = ["C:/Windows/Fonts/NotoSansKR-VF.ttf", "malgun.ttf", "NanumGothic.ttf", "NotoSansCJK-Regular.ttc"]
    names = extra or (["consola.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf", "Menlo.ttc"] if mono
             else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf", "Helvetica.ttc"])
    for n in names:
        try:
            f = ImageFont.truetype(n, size)
            if "NotoSansKR" in n:
                f.set_variation_by_name("Medium" if size >= 24 else "Regular")  # 가변 글꼴 기본은 Thin
            return f
        except OSError:
            pass
    return ImageFont.load_default()


def _fit(t, f, w):
    """Hard-wrap one line to pixel width w; continuation lines are indented."""
    out = []
    while f.getlength(t) > w and len(t) > 4:
        k = len(t)
        while k > 1 and f.getlength(t[:k]) > w:
            k -= 1
        cut = t.rfind(" ", 0, k)
        k = cut if cut > k // 2 else k
        out.append(t[:k])
        t = "  " + t[k:].lstrip()
    return out + [t]


def term(lines, size=14, title="terminal", width=PW, min_h=0):
    """Render text lines (str or (str, color)) as a terminal-style panel image."""
    f, lh = font(size), int(size * 1.45)
    kf = font(size, False, ["malgun.ttf", "NanumGothic.ttf", "NotoSansCJK-Regular.ttc"])  # Hangul fallback
    rows = []
    for ln in lines:
        t, c = (ln, FG) if isinstance(ln, str) else ln
        ff = kf if any(ord(ch) > 127 for ch in t) else f
        rows += [(x, c, ff) for x in _fit(t, ff, width - 24)]
    h = max(34 + len(rows) * lh + 18, min_h)
    im = Image.new("RGB", (width, h), PANEL)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, width, 26], fill=(33, 38, 45))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([10 + i * 18, 8, 20 + i * 18, 18], fill=c)
    d.text((80, 5), title, font=font(13, False), fill=DIM)
    y = 34
    for t, c, ff in rows:
        d.text((12, y), t, font=ff, fill=c)
        y += lh
    return im


def _wrap(text, f, w):
    out, cur = [], ""
    for word in text.split():
        if f.getlength((cur + " " + word).strip()) > w:
            out.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    return out + [cur]


def compose(before, after, cap_b, cap_a, out):
    """Two labelled panels on a dark background, one caption under each, 1600 px wide."""
    panels = []
    for im in (before, after):
        if im.width != PW:
            im = im.resize((PW, round(im.height * PW / im.width)), Image.LANCZOS)
        panels.append(im)
    ph = max(p.height for p in panels)
    cf, lf = font(17, False), font(26, False)
    caps = [_wrap(c, cf, PW) for c in (cap_b, cap_a)]
    H = M + 44 + ph + 14 + 24 * max(len(c) for c in caps) + M
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for i, (p, label, col, cap) in enumerate(zip(panels, (("이전", "이후") if KO else ("Before", "After")), (RED, GREEN), caps)):
        x = M + i * (PW + M)
        d.text((x, M), label, font=lf, fill=col)
        img.paste(p, (x, M + 44))
        for j, ln in enumerate(cap):
            d.text((x, M + 44 + ph + 14 + j * 24), ln, font=cf, fill=(170, 177, 187))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out)
    print("wrote", out, img.size)


import json, os, pathlib, random, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent

# synthetic catalog in the real metadata format: 300 made-up products, opaque ids (fixed seed)
rnd = random.Random(5)
KINDS = {"sofa": ("{} Fabric Sofa", (1.4, 2.4)), "chair": ("{} Dining Chair", (0.4, 0.7)), "table": ("{} Coffee Table", (0.5, 1.3)),
         "rug": ("{} Area Rug", (1.2, 3.0)), "lamp": ("{} Table Lamp", (0.2, 0.5)), "planter": ("{} Ceramic Planter", (0.15, 0.4))}
ADJ = ["Modern", "Rustic", "Compact", "Classic", "Nordic", "Velvet", "Oak", "Grand", "Urban", "Cozy"]
COLORS = ["Grey", "Black", "Beige", "Brown", "White", "Teal", "Navy"]
meta = []
for _ in range(300):
    kind = rnd.choice(list(KINDS))
    tmpl, (lo, hi) = KINDS[kind]
    oid = "B0" + "".join(rnd.choice("0123456789ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(8))
    w = round(rnd.uniform(lo, hi), 2)
    meta.append({"id": oid, "file": f"objects/{oid}/{oid}.glb", "name": tmpl.format(rnd.choice(ADJ)), "product_type": kind,
                 "color": rnd.choice(COLORS), "material": None, "size_metres": [w, round(w * rnd.uniform(0.4, 0.9), 2), round(w * rnd.uniform(0.3, 0.8), 2)],
                 "triangles": rnd.randint(2000, 90000), "pack_bytes": rnd.randint(150_000, 4_000_000), "lods": []})
home = pathlib.Path(tempfile.mkdtemp())
(home / "metadata.jsonl").write_text("\n".join(json.dumps(m) for m in meta), encoding="utf-8")

before = [("$ ls objects/ | head -n 16   # " + ("디스크에 있는 데이터셋 모습" if KO else "what the dataset looks like on disk"), DIM)] + \
         [(f"{m['id']}/{m['id']}.glb   {m['pack_bytes'] / 1e6:.1f} MB", FG) for m in meta[:16]] + \
         [(f"... {len(meta) - 16}" + (" 개 폴더가 더 있어요. 2 m 이하 소파는 어느 것일까요?" if KO else " more folders. Which one is a sofa under 2 m?"), AMBER)]

env = {**os.environ, "ABO_HOME": str(home), "PYTHONUTF8": "1", "PYTHONPATH": str(ROOT)}
after = []
for args in (["search", "소파", "--max-size", "2", "-n", "6"], ["search", "chair", "--color", "grey", "-n", "3"]):
    r = subprocess.run([sys.executable, "-m", "abo_finder", *args], capture_output=True, text=True, encoding="utf-8", env=env, cwd=ROOT)
    after.append((f"$ abo-finder {' '.join(args)}", DIM))
    after += [(l, GREEN) for l in (r.stdout + r.stderr).strip().splitlines()]
    after.append(("", FG))
h = 34 + 24 * 19
compose(term(before, 13, "데이터셋 폴더" if KO else "dataset folder", min_h=h), term(after[:-1], 12, "abo-finder", min_h=h),
        "가상 카탈로그(실제 메타데이터 형식의 가짜 제품 300개): 파일 이름이 의미 없는 id라 검색할 단서가 없어요." if KO else
        "Synthetic catalog (300 made-up products in the real metadata format): files named by opaque ids, nothing to search by.",
        "같은 카탈로그에서 abo-finder가 낸 실제 결과: 한국어 검색어, 크기 제한, 색 필터로 찾고 실제 크기와 삼각형 수까지 보여 줘요." if KO else
        "Real output of abo-finder on that same catalog: a Korean word, a size limit and a color filter, with real-world sizes and triangle counts.",
        str(ROOT / "assets" / ("before-after.ko.png" if KO else "before-after.png")))
