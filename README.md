<p align="center"><img src="assets/hero.png" alt="Find a real-size 3D model in 29 ms. 7,953 models, 98 categories." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-12_passing-00a888?style=flat-square" alt="12 tests passing">
  <img src="https://img.shields.io/badge/measured-7%2C953_models_in_29_ms-e76624?style=flat-square" alt="measured 7,953 models, 29 ms search">
</p>

<h1 align="center">🪑 Search 7,953 real-size 3D models in 29 ms,<br>in English or Korean.</h1>

<h3 align="center">A small command line for the Amazon Berkeley Objects glb set: search, look at thumbnails, download only the files you use.<br>Measured on one Windows PC against the real catalog.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🗂️ 7,953</h2><b>models in 98 categories</b><br><sub>real metres, Y-up, PBR textures, glb</sub></td>
<td align="center" width="33%"><h2>⚡ 29 ms</h2><b>median search</b><br><sub>8 queries x 20 runs, full scan, no index</sub></td>
<td align="center" width="33%"><h2>📦 1.22 MB</h2><b>median download per model</b><br><sub>12.2 GB for everything, you fetch only what you pick</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="#%EF%B8%8F-limits">⚠️ Limits</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Search latency for 8 queries, 25 to 38 ms each, Korean and English" width="100%"></p>

<p align="center"><img src="assets/demo.gif" alt="Typing a search for sofas, results appear with six real thumbnails" width="70%"></p>

## 🌱 New here?

Say you are building a 3D room on a computer and need a sofa that is really sofa-sized, not a giant or a toy. Amazon has published thousands of such models, but they sit in a 12 GB pile with unhelpful file names. This tool lets you type "sofa" (or `소파`), see small pictures, and download only the few files you want. It is for people who make 3D scenes, games or web 3D and do not want to dig through a huge download. The headline "29 ms" is how long one search takes, about a tenth of a blink, so results appear as fast as you can type.

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: a model folder named by opaque ids (synthetic 300-product catalog in the real metadata format). Right: real `abo-finder search` output on that catalog, with a Korean word, a size limit and a color filter. Regenerate with `python analysis/before_after.py`.

## 🤔 Why

You need a believable sofa, lamp or rug for a Blender or three.js scene, at the right size. The [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/) set has thousands of them as ready-to-open glb files, but the catalog is a 9 MB JSONL and the whole set is 12 GB. `abo-finder` searches the catalog, draws a contact sheet of thumbnails so you can choose by eye, and downloads just the ids you pick into a folder you name.

| Command | What it does |
|---|---|
| `search WORDS` | list matches; filters `--color`, `--max-size`, `--min-size`, `--max-tris`, `--strict` |
| `sheet WORDS` | contact sheet JPG of thumbnails (needs Pillow) |
| `get IDS --dest DIR` | download glb files (`--lod 1/2/3` for lighter versions) and print the credit line |
| `credit` | print the attribution string |

Korean words work too (`소파` is `sofa`, `검정` is `black`); the small Korean-to-English dictionary is the `KO` table in `abo_finder/__init__.py`.

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="search in Korean, get one model into a folder, credit, pytest passing" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/abo-finder
cd abo-finder
pip install -e .[sheet]                  # pillow is only needed for `sheet`
abo-finder search sofa --max-size 2.5 -n 10
abo-finder sheet sofa --max-size 2.5 -n 12 --out sheet.jpg
abo-finder get B07RG6ZCZ5 --lod 3 --dest ./models
```

The first run downloads the catalog (about 9 MB) and thumbnails one at a time with a 1 s pause. They go to `~/.cache/abo-finder`, or to the folder in the `ABO_HOME` environment variable. Models are written only to the `--dest` folder you give.

## 📊 Results

<table align="center">
<tr>
<td align="center"><img src="assets/categories.png" alt="Models per product type: chair 1,184, sofa 859, rug 817" width="100%"><br><sub><b>Fig. 1</b> 98 product types; chairs, sofas and rugs lead</sub></td>
<td align="center"><img src="assets/sizes.png" alt="Longest side histogram, median 1.03 m" width="100%"><br><sub><b>Fig. 2</b> median longest side is 1.03 m (real size)</sub></td>
</tr>
<tr>
<td align="center"><img src="assets/download-size.png" alt="Download size per model, median 1.22 MB" width="100%"><br><sub><b>Fig. 3</b> median 1.22 MB per model, 12.2 GB in total</sub></td>
<td align="center"><img src="assets/sheet.png" alt="Contact sheet of 12 real sofa thumbnails" width="100%"><br><sub><b>Fig. 4</b> a real contact sheet (12 thumbnails fetched at runtime, credit in the figure)</sub></td>
</tr>
</table>

**How measured:** `python analysis/measure.py` on an AMD64 (Family 25) Windows PC, Python 3.12.8, 2026-12-14. Search time is the median of 20 runs per query for 8 queries over all 7,953 entries; the 8 medians range from 24.7 to 37.9 ms and their median is 29 ms. Raw numbers: `analysis/results.json`.

**How to read the numbers:** for search time, lower is better. Under about 100 ms feels instant; 29 ms is well inside that, and a slow tool would be over a second. For download size, lower is better too: 1.22 MB per model is small (a phone photo is often 3 to 5 MB), while a large model could be tens of MB, which is why `--lod` exists. For the size histogram, a longest side near 1 m means a stool or a small table, and 2 m or more means a sofa or a rug, which is what "real size" lets you check.

## ⚙️ How it works

The catalog (`metadata.jsonl` from the Hugging Face dataset `codepawl/abo-glb`) is loaded into a list of dicts. A query is turned into whole-word regexes (`pot` does not match `pottery`, plural `s` is allowed) and every entry is checked against name, type, style, material, color and brand. Results are ranked: words in the product name first (the catalog's type field is often wrong, a bed filed as chair), then matching type, then the lighter file. `get` downloads one file with a `.part` temp name and skips files that already exist.

## ⚠️ Limits

- The catalog text is Amazon product data: names and types are noisy and colour names are free text (`Eerie Black`). Use `--strict` or the thumbnails when a search is loose.
- Search is a linear scan in pure Python; 29 ms is fine for 8k entries and would not scale to millions.
- Only English words (plus the small Korean table) are understood. There is no synonym search.
- Some models show brand logos; check before using them in public work.
- Measured on one machine and one network; download speed depends on the host, and I did not benchmark it.
- I did not open the downloaded glb files in Blender or three.js in this release; the dataset states they are standard glb.

## 📖 Words used here

- **3D model / glb:** a 3D object stored as one file. `glb` is a common file type that Blender, three.js and many viewers can open.
- **Blender / three.js:** Blender is a free 3D program. three.js is a toolkit for showing 3D inside a web page.
- **Real size (metres, Y-up):** the model is built at the size of the real object, measured in metres, and "up" in the file means the Y direction. So a 2 m sofa really is 2 m in your scene.
- **PBR textures:** surface pictures (colour, roughness and so on) that make wood look like wood and metal look like metal under light.
- **Catalog / metadata:** the list that describes every model (name, type, colour, brand) without containing the models themselves.
- **JSONL:** a plain text file with one record per line. Programs read it easily.
- **Command line (CLI):** a tool you use by typing a command in a terminal window instead of clicking buttons.
- **Thumbnail / contact sheet:** a thumbnail is a small preview picture. A contact sheet puts many of them on one page so you can choose by eye.
- **LOD (level of detail):** lighter versions of the same model with fewer details. `--lod 3` gives the lightest one.
- **Tris:** short for triangles. 3D surfaces are built from triangles, and more triangles means a heavier model (`--max-tris` sets a limit).
- **ms (millisecond):** one thousandth of a second.
- **Median:** the middle value when you sort all results. It is not thrown off by a few unusually slow or fast runs.
- **MB / GB:** units of file size. 1 GB is about 1,000 MB.
- **Regex (regular expression):** a short pattern used to match text, here to match whole words.
- **Linear scan / index:** a linear scan checks every entry one by one. An index is a prepared lookup table that avoids that. This tool has no index and is still fast for 7,953 entries.
- **Hugging Face dataset:** a website where people share data files. The catalog and models are downloaded from there.
- **MIT / CC BY 4.0:** licences. MIT lets you use the code freely. CC BY 4.0 lets you use the models if you credit the author.
- **pip / pytest / Pillow:** pip installs Python programs, pytest runs the tests, and Pillow is the picture library needed only for `sheet`.

## 📄 License and credit

The code in this repo is MIT. **The 3D models are not part of this repo and are not bundled.** They are Amazon Berkeley Objects, provided by Amazon.com under CC BY 4.0, via the `codepawl/abo-glb` Hugging Face dataset; the tool downloads them on request, and you must credit them when you use them. `abo-finder credit` (and `get`) prints this string:

```
3D models: Amazon Berkeley Objects (ABO) (c) Amazon.com, CC BY 4.0 (https://amazon-berkeley-objects.s3.amazonaws.com/) via codepawl/abo-glb
```

The thumbnails in the figures are fetched from the dataset and shown with that credit. See [CREDITS.md](CREDITS.md). Rebuild the figures: `python analysis/measure.py`, `python assets/src/render.py`, `python assets/src/make_pages.py`, `python assets/src/gif.py` (needs playwright and ffmpeg).

## ⭐ If this helped

A star helps others find it.
