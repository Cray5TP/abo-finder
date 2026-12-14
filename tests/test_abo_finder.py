"""Offline tests with a fake catalog: python -m pytest -q"""
import json

import pytest

import abo_finder as abo
from abo_finder import cli

FAKE = [
    {"id": "A1", "file": "objects/A1/A1.glb", "name": "Leather 2 Seater Sofa", "product_type": "sofa",
     "color": "Black", "material": "Leather", "size_metres": [1.4, 0.8, 0.8], "triangles": 20000, "pack_bytes": 500000,
     "lods": [{"file": "lods/A1/A1_lod1.glb"}, {"file": "lods/A1/A1_lod2.glb"}]},
    {"id": "A2", "file": "objects/A2/A2.glb", "name": "Ceramic planter pot", "product_type": "planter",
     "color": "Teal", "material": None, "size_metres": [0.2, 0.2, 0.2], "triangles": 3000, "pack_bytes": 200000, "lods": []},
    {"id": "A3", "file": "objects/A3/A3.glb", "name": "Pottery side table", "product_type": "table",
     "color": "Brown", "material": "Wood", "size_metres": [0.5, 0.6, 0.5], "triangles": 9000, "pack_bytes": 300000, "lods": []},
    {"id": "A4", "file": "objects/A4/A4.glb", "name": "Big sectional sofa", "product_type": "sofa",
     "color": "Grey", "material": "Fabric", "size_metres": [3.1, 0.9, 1.9], "triangles": 90000, "pack_bytes": 2000000, "lods": []},
]


@pytest.fixture()
def meta(tmp_path, monkeypatch):
    monkeypatch.setenv("ABO_HOME", str(tmp_path / "cache"))
    (tmp_path / "cache").mkdir()
    (tmp_path / "cache" / "metadata.jsonl").write_text("\n".join(json.dumps(m) for m in FAKE), encoding="utf-8")
    return abo.load_meta()


def test_home_env_and_default(monkeypatch, tmp_path):
    monkeypatch.setenv("ABO_HOME", str(tmp_path))
    assert abo.home() == tmp_path
    monkeypatch.delenv("ABO_HOME")
    assert abo.home().parts[-2:] == (".cache", "abo-finder")


def test_korean_query_and_color(meta):
    assert [m["id"] for m in abo.search(meta, ["소파"], color="검정")] == ["A1"]


def test_word_boundary_pot_not_pottery(meta):
    assert [m["id"] for m in abo.search(meta, ["pot"])] == ["A2"]


def test_size_filter_and_light_first(meta):
    assert [m["id"] for m in abo.search(meta, ["sofa"])] == ["A1", "A4"]  # lighter file first
    assert [m["id"] for m in abo.search(meta, ["sofa"], max_size=2.0)] == ["A1"]


def test_name_hit_ranks_before_wrong_type_and_strict():
    bad = {"id": "B1", "name": "Wood Queen Bed", "product_type": "chair", "color": "Brown", "material": "Wood",
           "size_metres": [1.8, 1.1, 2.1], "triangles": 1, "pack_bytes": 1}
    good = {"id": "B2", "name": "Wood Dining Chair", "product_type": "chair", "color": "Brown", "material": "Wood",
            "size_metres": [0.5, 1.0, 0.5], "triangles": 1, "pack_bytes": 9}
    assert [m["id"] for m in abo.search([bad, good], ["의자", "나무"])] == ["B2", "B1"]
    assert [m["id"] for m in abo.search([bad, good], ["의자", "나무"], strict=True)] == ["B2"]


def test_lod_path(meta):
    m = abo.by_id(meta, "A1")
    assert abo.remote_file(m, None) == "objects/A1/A1.glb"
    assert abo.remote_file(m, 2) == "lods/A1/A1_lod2.glb"


def test_unknown_id_exits(meta):
    with pytest.raises(SystemExit):
        abo.by_id(meta, "ZZZ")


def test_credit_command(capsys):
    assert cli.main(["credit"]) == 0
    assert "CC BY 4.0" in capsys.readouterr().out


def test_get_goes_to_dest_and_prints_credit(meta, tmp_path, monkeypatch, capsys):
    def fake(rel, dst):  # no network: write a stub file where the real one would go
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(b"glb")
        return dst
    monkeypatch.setattr(cli, "download", fake)
    dest = tmp_path / "my models"
    assert cli.main(["get", "A1", "--lod", "1", "--dest", str(dest)]) == 0
    assert (dest / "A1_lod1.glb").read_bytes() == b"glb"
    assert abo.CREDIT in capsys.readouterr().out


def test_get_requires_dest():
    with pytest.raises(SystemExit):
        cli.main(["get", "A1"])


def test_download_skips_existing(tmp_path, monkeypatch):
    f = tmp_path / "x.glb"
    f.write_bytes(b"1")
    monkeypatch.setattr(abo.urllib.request, "urlopen", lambda *a, **k: pytest.fail("network used"))
    assert abo.download("objects/x.glb", f) == f


def test_contact_sheet_offline(meta, tmp_path, monkeypatch):
    PIL = pytest.importorskip("PIL.Image")
    def fake_thumb(m):
        p = tmp_path / f"{m['id']}.png"
        PIL.new("RGB", (64, 64), "red").save(p)
        return p
    monkeypatch.setattr(abo, "thumb", fake_thumb)
    out = abo.contact_sheet(meta[:3], tmp_path / "s.jpg", cols=2, tile=64)
    assert out.exists() and PIL.open(out).size == (128, 188)
