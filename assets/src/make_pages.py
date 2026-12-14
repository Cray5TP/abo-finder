"""Runs the real commands and writes terminal.html + demo.html with their real output.
Needs out/cache from analysis/measure.py (catalog + thumbnails). Then: python gif.py"""
import html, json, os, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
OUT = ROOT / "out"
(OUT / "demo").mkdir(parents=True, exist_ok=True)
ENV = {**os.environ, "ABO_HOME": str(OUT / "cache"), "PYTHONPATH": str(ROOT), "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}


def run(args, cwd):
    r = subprocess.run([sys.executable, *args], cwd=cwd, env=ENV, capture_output=True, text=True, encoding="utf-8", check=True)
    return (r.stdout + r.stderr).rstrip("\n")


def cmd(args, cwd=OUT / "demo"):
    return ["cmd", "python -m " + " ".join(args[1:]) if args[0] == "-m" else " ".join(args)], run(args, cwd)


steps = []
for a in (["-m", "abo_finder", "search", "소파", "--color", "검정", "--max-size", "2.5", "-n", "4"],
          ["-m", "abo_finder", "get", "B07RG6ZCZ5", "--lod", "3", "--dest", "models"],
          ["-m", "abo_finder", "credit"]):
    c, o = cmd(a)
    steps += [c, ["out", html.escape(o)]]
c, o = cmd(["-m", "pytest", "-q"], ROOT)
steps += [c, ["out", html.escape(o.replace(" passed", " passed")).replace("passed", "<span class='o'>passed</span>", 1)]]

t = (HERE / "terminal.tpl").read_text(encoding="utf-8").replace("@@STEPS@@", json.dumps(steps))
(HERE / "terminal.html").write_text(t, encoding="utf-8")

# demo: typed search, then the first six thumbnails appear
d1 = run(["-m", "abo_finder", "search", "sofa", "--max-size", "2.5", "-n", "6"], OUT / "demo")
lines = d1.splitlines()
ids = [l.split()[0] for l in lines[1:]]
d = (HERE / "demo.tpl").read_text(encoding="utf-8")
d = d.replace("@@LINES@@", json.dumps([html.escape(l) for l in lines])).replace("@@IDS@@", json.dumps(ids))
(HERE / "demo.html").write_text(d, encoding="utf-8")
print("wrote terminal.html demo.html", ids)
