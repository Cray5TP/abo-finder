"""Measures the catalog and search speed, fetches a few thumbnails (sequential, 1 s apart) and writes
analysis/results.json + assets/sheet_*.jpg. Run: python analysis/measure.py   (needs network once, pillow)"""
import collections, json, os, platform, statistics, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("ABO_HOME", str(ROOT / "out" / "cache"))
sys.path.insert(0, str(ROOT))
import abo_finder as abo

t0 = time.perf_counter()
meta = abo.load_meta()
load_s = time.perf_counter() - t0

QUERIES = [["sofa"], ["소파"], ["chair", "wood"], ["의자", "나무"], ["lamp"], ["rug"], ["table"], ["bookcase"]]
lat = {}
for q in QUERIES:
    runs = []
    for _ in range(20):
        t = time.perf_counter(); hits = abo.search(meta, q); runs.append((time.perf_counter() - t) * 1000)
    lat[" ".join(q)] = {"hits": len(hits), "median_ms": round(statistics.median(runs), 1), "max_ms": round(max(runs), 1)}

types = collections.Counter(m.get("product_type") for m in meta)
sizes = [max(m["size_metres"]) for m in meta if m.get("size_metres")]
mb = [m["pack_bytes"] / 1e6 for m in meta if m.get("pack_bytes")]

# a small real contact sheet: 12 thumbnails of sofas, fetched one by one
hits = abo.search(meta, ["sofa"], max_size=2.5)[:12]
abo.contact_sheet(hits, ROOT / "assets" / "sheet_sofa.jpg", cols=4, tile=256)

wide = abo.contact_sheet(hits, ROOT / "assets" / "sheet_wide.jpg", cols=6, tile=160)
def hist(vals, edges):
    return [sum(lo <= v < hi for v in vals) for lo, hi in zip(edges, edges[1:])]
SIDE = [0, 0.25, 0.5, 1, 1.5, 2, 3, 100]
PACK = [0, 0.25, 0.5, 1, 2, 4, 1000]
R = {
    "date": time.strftime("%Y-%m-%d"), "machine": f"{platform.processor() or platform.machine()}, {platform.system()}, Python {platform.python_version()}",
    "objects": len(meta), "categories": len(types), "top_categories": types.most_common(8),
    "median_longest_side_m": round(statistics.median(sizes), 2), "median_pack_mb": round(statistics.median(mb), 2),
    "total_pack_gb": round(sum(mb) / 1e3, 1), "catalog_load_s": round(load_s, 2),
    "search_ms": lat, "search_median_ms_all": round(statistics.median(v["median_ms"] for v in lat.values()), 1),
    "side_edges_m": SIDE, "side_hist": hist(sizes, SIDE), "pack_edges_mb": PACK, "pack_hist": hist(mb, PACK),
    "sheet_ids": [m["id"] for m in hits],
}
(ROOT / "analysis" / "results.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
print(json.dumps(R, indent=1))
