<p align="center"><img src="assets/hero.ko.png" alt="Find a real-size 3D model in 29 ms. 7,953 models, 98 categories." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-12_passing-00a888?style=flat-square" alt="12 tests passing">
  <img src="https://img.shields.io/badge/measured-7%2C953_models_in_29_ms-e76624?style=flat-square" alt="measured 7,953 models, 29 ms search">
</p>

<h1 align="center">🪑 실제 크기 3D 모델 7,953개를 29 ms에 검색해요,<br>영어로도 한국어로도.</h1>

<h3 align="center">Amazon Berkeley Objects glb 모음을 검색하고, 썸네일을 눈으로 고르고, 쓸 파일만 받는 작은 명령줄 도구예요.<br>실제 목록으로 Windows PC 한 대에서 쟀어요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🗂️ 7,953</h2><b>98개 종류의 모델</b><br><sub>실제 미터 크기, Y 위, PBR 질감, glb</sub></td>
<td align="center" width="33%"><h2>⚡ 29 ms</h2><b>검색 중앙값</b><br><sub>질의 8개 x 20회, 전체 훑기, 색인 없음</sub></td>
<td align="center" width="33%"><h2>📦 1.22 MB</h2><b>모델 하나당 받는 크기(중앙값)</b><br><sub>전체는 12.2 GB, 고른 것만 받아요</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="#%EF%B8%8F-한계">⚠️ 한계</a> · <a href="README.md">🇬🇧 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="Search latency for 8 queries, 25 to 38 ms each, Korean and English" width="100%"></p>

<p align="center"><img src="assets/demo.gif" alt="Typing a search for sofas, results appear with six real thumbnails" width="70%"></p>

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="Before and after" width="100%"></p>

왼쪽은 알 수 없는 ID로만 이름 붙은 모델 폴더(실제 메타데이터 형식의 가상 300개 카탈로그), 오른쪽은 같은 카탈로그에 한국어 단어·크기 제한·색 필터로 `abo-finder search`를 돌린 실제 출력이에요. `python analysis/before_after.py`로 다시 만들 수 있어요.

## 🤔 왜 만들었나요

블렌더나 three.js 장면에 맞는 크기의 소파·램프·러그가 필요할 때가 있어요. [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/)에는 바로 열 수 있는 glb가 수천 개 있지만, 목록은 9 MB짜리 JSONL이고 전체는 12 GB예요. `abo-finder`는 목록을 검색하고, 썸네일 모음 그림을 만들어 눈으로 고르게 하고, 고른 id만 지정한 폴더에 받아요.

| 명령 | 하는 일 |
|---|---|
| `search 낱말` | 일치하는 모델 목록. 필터: `--color`, `--max-size`, `--min-size`, `--max-tris`, `--strict` |
| `sheet 낱말` | 썸네일 모음 JPG (Pillow 필요) |
| `get ID들 --dest 폴더` | glb 받기(`--lod 1/2/3`은 가벼운 판), 출처 문구도 같이 출력 |
| `credit` | 출처 표기 문구 출력 |

한국어 낱말도 돼요(`소파`는 `sofa`, `검정`은 `black`). 작은 한영 사전은 `abo_finder/__init__.py`의 `KO` 표예요.

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="한국어로 검색, 모델 하나를 폴더에 받기, 출처 문구, pytest 통과" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/abo-finder
cd abo-finder
pip install -e .[sheet]                  # pillow는 `sheet`에만 필요해요
abo-finder search sofa --max-size 2.5 -n 10
abo-finder sheet sofa --max-size 2.5 -n 12 --out sheet.jpg
abo-finder get B07RG6ZCZ5 --lod 3 --dest ./models
```

처음 실행하면 목록(약 9 MB)과 썸네일을 1초 간격으로 하나씩 받아요. 저장 위치는 `~/.cache/abo-finder`이고, 환경 변수 `ABO_HOME`으로 바꿀 수 있어요. 모델은 `--dest`로 준 폴더에만 저장해요.

## 📊 결과

<table align="center">
<tr>
<td align="center"><img src="assets/categories.ko.png" alt="종류별 모델 수: chair 1,184, sofa 859, rug 817" width="100%"><br><sub><b>그림 1</b> 상품 종류 98개, 의자·소파·러그가 많아요</sub></td>
<td align="center"><img src="assets/sizes.ko.png" alt="가장 긴 변 분포, 중앙값 1.03 m" width="100%"><br><sub><b>그림 2</b> 가장 긴 변의 중앙값은 1.03 m(실제 크기)</sub></td>
</tr>
<tr>
<td align="center"><img src="assets/download-size.ko.png" alt="모델당 받는 크기, 중앙값 1.22 MB" width="100%"><br><sub><b>그림 3</b> 모델당 중앙값 1.22 MB, 전체 12.2 GB</sub></td>
<td align="center"><img src="assets/sheet.ko.png" alt="소파 썸네일 12개 모음" width="100%"><br><sub><b>그림 4</b> 실제 썸네일 모음(실행 중 받은 12개, 그림 안에 출처 표기)</sub></td>
</tr>
</table>

**측정 방법:** 2026-12-14, AMD64(Family 25) Windows PC, Python 3.12.8에서 `python analysis/measure.py`. 검색 시간은 질의 8개를 각각 20번 돌린 중앙값이고, 7,953개 전체를 훑어요. 8개 중앙값은 24.7~37.9 ms, 그 중앙값은 29 ms예요. 원본 수치는 `analysis/results.json`에 있어요.

## ⚙️ 동작 방식

Hugging Face 데이터셋 `codepawl/abo-glb`의 `metadata.jsonl`을 읽어 dict 목록으로 둬요. 검색어는 낱말 단위 정규식으로 바꿔요(`pot`은 `pottery`와 안 맞고 복수 `s`는 허용). 이름·종류·스타일·재질·색·브랜드에서 찾고, 상품명에 낱말이 있는 것을 먼저, 그다음 종류가 맞는 것, 그다음 가벼운 파일 순으로 정렬해요(원본 종류 칸이 틀린 경우가 많아요. 침대가 chair로 되어 있기도 해요). `get`은 `.part` 임시 이름으로 받고, 이미 있는 파일은 건너뛰어요.

## ⚠️ 한계

- 목록은 Amazon 상품 정보라 이름·종류가 지저분하고 색 이름도 자유 문장이에요(`Eerie Black`). 결과가 느슨하면 `--strict`나 썸네일로 골라요.
- 검색은 순수 파이썬 선형 훑기예요. 8천 개엔 충분하지만 수백만 개로는 안 늘어나요.
- 영어(와 작은 한국어 표)만 알아들어요. 동의어 검색은 없어요.
- 브랜드 로고가 보이는 모델이 있어요. 공개 작업에 쓰기 전에 확인하세요.
- PC 한 대, 네트워크 한 곳에서만 쟀어요. 받는 속도는 서버에 따라 달라요. 따로 재지 않았어요.
- 받은 glb를 이번 릴리스에서 블렌더나 three.js로 열어 보지는 않았어요. 데이터셋 설명은 표준 glb라고 해요.

## 📄 라이선스와 출처

이 저장소의 코드는 MIT예요. **3D 모델은 이 저장소에 들어 있지 않아요.** Amazon.com이 CC BY 4.0으로 제공하는 Amazon Berkeley Objects이고, `codepawl/abo-glb` Hugging Face 데이터셋으로 받아요. 쓸 때는 반드시 출처를 적어야 해요. `abo-finder credit`(과 `get`)이 아래 문구를 출력해요.

```
3D models: Amazon Berkeley Objects (ABO) (c) Amazon.com, CC BY 4.0 (https://amazon-berkeley-objects.s3.amazonaws.com/) via codepawl/abo-glb
```

그림 속 썸네일은 데이터셋에서 받아 이 출처와 함께 보여 줘요. [CREDITS.md](CREDITS.md)를 보세요. 그림 다시 만들기: `python analysis/measure.py`, `python assets/src/render.py`, `python assets/src/make_pages.py`, `python assets/src/gif.py` (playwright·ffmpeg 필요).

## ⭐ 도움이 됐다면

별을 눌러 주시면 다른 분들이 찾기 쉬워져요.
