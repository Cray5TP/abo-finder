"""abo-finder: search, preview and download Amazon Berkeley Objects (ABO) glb models.

Catalog + thumbnails come from the Hugging Face dataset codepawl/abo-glb. Models are real-size
(metres), Y-up, PBR, meshopt-compressed glb files that Blender 4.x/5.x and three.js open directly.
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.request
from pathlib import Path

BASE_URL = "https://huggingface.co/datasets/codepawl/abo-glb/resolve/main/"
CREDIT = ("3D models: Amazon Berkeley Objects (ABO) (c) Amazon.com, CC BY 4.0 "
          "(https://amazon-berkeley-objects.s3.amazonaws.com/) via codepawl/abo-glb")
PAUSE = 1.0  # seconds between requests to the host

# Korean -> English words used in the catalog (data, not UI). English queries work as-is.
KO = {
    "의자": "chair", "소파": "sofa", "러그": "rug", "카펫": "rug", "탁자": "table", "테이블": "table",
    "책상": "desk", "조명": "lamp", "램프": "lamp", "스탠드": "lamp", "전등": "light", "스툴": "stool",
    "오토만": "ottoman", "쿠션": "pillow", "베개": "pillow", "침대": "bed", "헤드보드": "headboard",
    "선반": "shelf", "책장": "bookcase", "수납": "storage", "서랍": "drawer", "서랍장": "dresser",
    "옷장": "wardrobe", "캐비닛": "cabinet", "거울": "mirror", "액자": "wall art", "그림": "wall art",
    "화분": "planter", "시계": "clock", "바구니": "basket", "휴지통": "trash", "그릇": "bowl",
    "프라이팬": "fry pan", "선풍기": "fan", "에어컨": "air conditioner", "제습기": "dehumidifier",
    "매트리스": "mattress", "사다리": "ladder", "촛대": "candle holder", "옷걸이": "clothes rack",
    "빈백": "bean bag", "모니터": "display", "식탁": "dining", "벤치": "bench", "매트": "mat",
    "커튼": "curtain", "꽃병": "vase", "가방": "bag", "사무": "office", "파쇄기": "shredder", "텐트": "shelter",
    "검정": "black", "검은": "black", "흰": "white", "하양": "white", "회색": "grey", "갈색": "brown",
    "빨강": "red", "파랑": "blue", "초록": "green", "노랑": "yellow", "베이지": "beige",
    "나무": "wood", "원목": "wood", "가죽": "leather", "금속": "metal", "철제": "metal", "유리": "glass",
    "천": "fabric", "벨벳": "velvet", "대리석": "marble", "플라스틱": "plastic",
}
SEARCH_FIELDS = ("name", "product_type", "style", "material", "color", "brand")


def home() -> Path:
    """Cache folder for the catalog and thumbnails: $ABO_HOME or ~/.cache/abo-finder."""
    return Path(os.environ.get("ABO_HOME") or Path.home() / ".cache" / "abo-finder")


def download(rel: str, dst: Path) -> Path:
    """Fetch one file of the dataset to dst (skipped if it already exists)."""
    if dst.exists() and dst.stat().st_size > 0:
        return dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".part")
    req = urllib.request.Request(BASE_URL + rel, headers={"User-Agent": "abo-finder/0.1"})
    with urllib.request.urlopen(req, timeout=120) as r, tmp.open("wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    tmp.replace(dst)
    time.sleep(PAUSE)
    return dst


def load_meta() -> list[dict]:
    path = home() / "metadata.jsonl"
    if not path.exists():
        print(f"downloading catalog to {path} (about 9 MB, once)")
        download("metadata.jsonl", path)
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def to_terms(words: list[str]) -> list[str]:
    return [KO.get(w, w).lower() for w in words]


def _blob(m: dict) -> str:
    return " ".join(str(m.get(k) or "") for k in SEARCH_FIELDS).lower()


def _fits(m: dict, want_color: str | None, max_size: float | None, min_size: float | None,
          max_tris: int | None) -> bool:
    if want_color and want_color not in str(m.get("color") or "").lower():
        return False
    biggest = max(m.get("size_metres") or [0])
    if (max_size and biggest > max_size) or (min_size and biggest < min_size):
        return False
    return not (max_tris and (m.get("triangles") or 0) > max_tris)


def search(meta: list[dict], words: list[str], color: str | None = None, max_size: float | None = None,
           min_size: float | None = None, max_tris: int | None = None, strict: bool = False) -> list[dict]:
    """Models that contain every word. Name hits rank first (the catalog's product_type is often wrong:
    a bed filed as chair), then matching type, then the lighter file. strict=True requires all words in the name."""
    terms = to_terms(words)
    want_color = KO.get(color, color).lower() if color else None
    pats = [re.compile(rf"\b{re.escape(t)}s?\b") for t in terms]  # whole words (pot != pottery), plural ok
    hits = []
    for m in meta:
        if not (all(p.search(_blob(m)) for p in pats) and _fits(m, want_color, max_size, min_size, max_tris)):
            continue
        name = str(m.get("name") or "").lower()
        name_hit = all(p.search(name) for p in pats)
        if strict and not name_hit:
            continue
        type_hit = any(t in str(m.get("product_type") or "").lower() for t in terms)
        hits.append(((not name_hit, not type_hit, m.get("pack_bytes") or 0), m))
    return [m for _, m in sorted(hits, key=lambda h: h[0])]


def row(m: dict) -> str:
    w, h, d = (m.get("size_metres") or [0, 0, 0])[:3]
    return (f"{m['id']}  {str(m.get('product_type') or '-')[:14]:14}  {w:.2f}x{h:.2f}x{d:.2f}m  "
            f"{(m.get('triangles') or 0) // 1000:>4}k tris  {(m.get('pack_bytes') or 0) / 1e6:4.1f}MB  "
            f"{str(m.get('color') or '-')[:10]:10}  {str(m.get('name') or '')[:60]}")


def by_id(meta: list[dict], oid: str) -> dict:
    for m in meta:
        if m["id"] == oid:
            return m
    raise SystemExit(f"unknown id: {oid}")


def remote_file(m: dict, lod: int | None) -> str:
    if lod:
        return next(x["file"] for x in m["lods"] if x["file"].endswith(f"_lod{lod}.glb"))
    return m["file"]


def thumb(m: dict) -> Path:
    """Thumbnail of one model, fetched into the cache on first use."""
    return download(f"thumbs/{m['id']}.webp", home() / "thumbs" / f"{m['id']}.webp")


def contact_sheet(hits: list[dict], out: Path, cols: int = 8, tile: int = 192) -> Path:
    from PIL import Image, ImageDraw  # pip install pillow
    if not hits:
        raise SystemExit("no results, nothing to draw")
    rows = (len(hits) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tile, rows * (tile + 30)), "white")
    draw = ImageDraw.Draw(sheet)
    for n, m in enumerate(hits):
        x, y = (n % cols) * tile, (n // cols) * (tile + 30)
        sheet.paste(Image.open(thumb(m)).convert("RGB").resize((tile, tile)), (x, y))
        size = "x".join(f"{v:.1f}" for v in (m.get("size_metres") or [])[:3])
        draw.text((x + 3, y + tile + 2), m["id"], fill="black")
        draw.text((x + 3, y + tile + 15), f"{size}m", fill="gray")
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    return out
