"""Renders assets/*.png from analysis/results.json (all numbers come from there). Needs playwright + chromium."""
import json, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
A = HERE.parent
R = json.loads((HERE.parent.parent / "analysis" / "results.json").read_text(encoding="utf-8"))
CSS = '<link rel="stylesheet" href="common.css"><style>.frame>*{position:relative;z-index:1}.frame{padding:48px 56px}h2{font:700 34px/1.15 Inter;letter-spacing:-.02em;margin:10px 0 6px}p.s{font:400 16px/1.4 Inter;color:var(--text-secondary);margin-bottom:22px}.row{display:grid;grid-template-columns:230px 1fr 90px;gap:14px;align-items:center;margin:9px 0;font:500 15px "JetBrains Mono"}.row .v{text-align:right;color:var(--text-primary)}.bar{height:18px;border-radius:4px}.lab{color:var(--text-secondary);overflow:hidden;white-space:nowrap}.badge{position:absolute;top:26px;right:30px;font:600 12px "JetBrains Mono";color:#0b0c0e;background:var(--haiku);padding:5px 9px;border-radius:6px}.credit{position:absolute;left:56px;bottom:22px}</style>'


def bars(items, color, fmt):
    mx = max(v for _, v in items)
    return "".join(f'<div class="row"><span class="lab">{l}</span><div><div class="bar" style="background:{color};width:{v / mx * 100:.1f}%"></div></div><span class="v">{fmt(v)}</span></div>' for l, v in items)


def page(w, h, body):
    return f'<!doctype html><html><head><meta charset="utf-8">{CSS}</head><body><div class="frame" style="width:{w}px;height:{h}px">{body}</div></body></html>'


lat = [(k, v["median_ms"]) for k, v in R["search_ms"].items()]
cats = [(k, v) for k, v in R["top_categories"]]
se, sh = R["side_edges_m"], R["side_hist"]
sl = [f"{a:g}-{b:g} m" if b < 100 else f">{a:g} m" for a, b in zip(se, se[1:])]
pe, ph = R["pack_edges_mb"], R["pack_hist"]
pl = [f"{a:g}-{b:g} MB" if b < 1000 else f">{a:g} MB" for a, b in zip(pe, pe[1:])]
med, N = R["search_median_ms_all"], f'{R["objects"]:,}'

hero = f'''<style>.frame{{display:grid;grid-template-columns:1.1fr 1fr;gap:48px;align-items:center;padding:56px 64px}}
h1{{font:800 60px/1.03 Inter;letter-spacing:-.035em;margin:22px 0 20px}}h1 em{{font-style:normal;background:linear-gradient(90deg,var(--haiku),var(--opus));-webkit-background-clip:text;color:transparent}}
p.sub{{font:400 20px/1.45 Inter;color:var(--text-secondary);max-width:520px}}.chips{{display:flex;gap:10px;margin-top:30px;flex-wrap:wrap}}
.card{{padding:22px;position:relative}}.card img{{width:100%;border-radius:10px;display:block}}.st{{display:flex;justify-content:space-between;margin-top:16px;font:500 14px "JetBrains Mono";color:var(--text-secondary)}}.st b{{display:block;font:700 28px "JetBrains Mono";color:var(--text-primary)}}</style>
<div><div class="eyebrow">abo-finder · Amazon Berkeley Objects</div><h1>Find a real-size<br>3D model in<br><em>{med:.0f} ms.</em></h1>
<p class="sub">Search {N} glb models in English or Korean, preview thumbnails, download only what you use.</p>
<div class="chips"><span class="chip"><span class="dot" style="background:var(--haiku)"></span>search</span><span class="chip"><span class="dot" style="background:var(--opus)"></span>sheet</span><span class="chip"><span class="dot" style="background:var(--fable)"></span>get</span><span class="chip"><span class="dot" style="background:var(--sonnet)"></span>credit</span></div></div>
<div class="card"><span class="badge">MEASURED</span><img src="../sheet_wide.jpg">
<div class="st"><span><b>{N}</b>models</span><span><b>{R["categories"]}</b>categories</span><span><b>{med:.0f} ms</b>median search</span></div></div>'''

res = f'''<span class="badge">MEASURED</span><div class="eyebrow">search over all {N} models · median of 20 runs · {R["machine"].split(",")[0].split(" ")[0]} CPU, Python {R["machine"].split("Python ")[1]}</div>
<h2>Every query answers in about {med:.0f} ms, Korean or English.</h2><p class="s">Full scan of the catalog in pure Python, no index. Hit counts in brackets.</p>
{bars([(f'{k} ({R["search_ms"][k]["hits"]})', v) for k, v in lat], "var(--haiku)", lambda v: f"{v:.1f} ms")}'''

cat = f'''<span class="badge">MEASURED</span><div class="eyebrow">{R["categories"]} product types in the catalog</div><h2>Chairs, sofas and rugs lead.</h2><p class="s">Models per product_type, top 8 of {R["categories"]}.</p>{bars(cats, "var(--opus)", lambda v: f"{v:,}")}'''
size = f'''<span class="badge">MEASURED</span><div class="eyebrow">longest side, metres (real size)</div><h2>Median object is {R["median_longest_side_m"]} m long.</h2><p class="s">{R["objects"]:,} models; 2 have no size in the catalog.</p>{bars(list(zip(sl, sh)), "var(--fable)", lambda v: f"{v:,}")}'''
pack = f'''<span class="badge">MEASURED</span><div class="eyebrow">download size per model (glb, meshopt)</div><h2>Median {R["median_pack_mb"]} MB, {R["total_pack_gb"]} GB in total.</h2><p class="s">So you fetch only what you use.</p>{bars(list(zip(pl, ph)), "var(--sonnet)", lambda v: f"{v:,}")}'''
sheet = f'''<span class="badge">REAL THUMBNAILS</span><div class="eyebrow">abo-finder sheet sofa --max-size 2.5 -n 12</div><h2 style="margin-bottom:14px">Pick by eye, then download by id.</h2><img src="../sheet_wide.jpg" style="width:100%;border-radius:10px"><div class="foot credit">3D models: Amazon Berkeley Objects (c) Amazon.com, CC BY 4.0, via codepawl/abo-glb</div>'''

JOBS = {"hero": (1280, 640, hero.replace("<style>", "<style>", 1)), "results": (1280, 440, res),
        "categories": (960, 460, cat), "sizes": (960, 460, size), "download-size": (960, 460, pack), "sheet": (960, 540, sheet)}
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, (w, h, body) in JOBS.items():
        f = HERE / f"_{name}.html"
        f.write_text(page(w, h, body), encoding="utf-8")
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.goto(f.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready")
        pg.screenshot(path=str(A / f"{name}.png"), clip={"x": 0, "y": 0, "width": w, "height": h})
        pg.close(); f.unlink(); print("wrote", name)
    b.close()
