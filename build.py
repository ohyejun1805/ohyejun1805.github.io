"""오예준 포트폴리오 웹판 빌드.

src/content.py(분야별 원고) + src/diagrams/*.svg + src/site.css → docs/ (GitHub Pages 게시 폴더)
  docs/index.html            홈: 관심 분야, 만든 로봇, 프로젝트 한눈에
  docs/vision/index.html     Vision
  docs/robotics/index.html   로보틱스·자율주행
  docs/ai/index.html         ML·AI
  docs/process/index.html    공정 자동화
  docs/driving/index.html    예전 주소 → robotics/ 로 이동

실행:  python build.py
사진은 상위 폴더의 photos/ 에서, 폰트는 assets/fonts/ 에서 가져온다.
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PROFILE = HERE.parent
SRC = HERE / "src"
OUT = HERE / "docs"
PHOTOS = PROFILE / "photos"
FONTS = PROFILE / "assets" / "fonts"
sys.path.insert(0, str(SRC))
from content import ENTRIES, PROJECTS, SECTORS  # noqa: E402

SITE_URL = "https://ohyejun1805.github.io/"
EMAIL = "yjun1805@naver.com"
GITHUB = "https://github.com/ohyejun1805"
SECTOR_ORDER = ["vision", "robotics", "ai", "process"]
PROJECT_ORDER = ["couv", "roverx", "campus", "alm", "dispensing", "uavugv", "gigacha", "lab", "bdd", "vla"]
HOME_THESIS = "로봇 인지와 자율주행,<br>머신비전 기반 공정 제어"
HOME_INTRO = ("카메라 영상으로 주행 가능 영역을 분할하고, LiDAR로 구축한 지도에서 로봇의 위치를 추정합니다. "
              "접착제 도포 시뮬레이터에서는 영상으로 측정한 도포 폭을 펌프 제어에 활용했습니다.")

STRIP = [
    ("r1-couv-robot.jpg", "Co-UV 화재 순찰 로봇", "TurtleBot3 · Jetson · 열화상", "50% 50%", "robotics#couv"),
    ("p2-alm-robot.jpg", "ALM 4륜 독립조향", "Livox MID-360 · Nav2 · STM32", "50% 40%", "robotics#alm"),
    ("r2-rover-day.jpg", "ROVER-X 모래 지형 로버", "Leo Rover · RGB-D · ESKF", "50% 65%", "robotics#roverx"),
    ("p5-hlmando-car.jpg", "HL만도 1/5 스케일카", "기가차 자율주행 동아리", "50% 80%", "robotics#gigacha"),
]

AWARDS = """<li><b>대상</b><span>2026 Advantech AIoT Innoworks<small>Co-UV 순찰 로봇 · 인하대학교 총장상 · 2026.12.17</small></span></li>
          <li><b>금상</b><span>에어로텍 트랙 경진대회<small>Co-UV 화재 순찰 로봇 · 팀 성과 · 2026.10</small></span></li>
          <li><b>장려상</b><span>2026-2 연구동향분석 포스터 경진대회<small>VLA 로봇 연구 분석 · 단독</small></span></li>
          <li><b>수행</b><span>한이음 드림업(ICT멘토링)<small>캠퍼스 자율 배송 로봇 · 2026.04–10</small></span></li>
          <li><b>참가</b><span>2026 대학생 AI·SW 모빌리티 경진대회<small>KATRI · THE GIGACHA · 2026.10.30–31</small></span></li>"""

SPRITE = """<svg width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute">
  <defs><g id="st-n"><circle r="1.85" fill="#FFFFFF"/><circle r="1.2" fill="#FFFFFF" stroke="#1B2F55" stroke-width="0.6"/></g></defs>
</svg>"""

FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" fill="#1B2F55"/><text x="16" y="23" text-anchor="middle" font-family="Malgun Gothic, sans-serif" font-weight="800" font-size="19" fill="#fff">오</text></svg>"""


# ── 공통 ─────────────────────────────────────────────────
def href(target: str | None, depth: int) -> str:
    """target: None=홈, 'vision' 등. depth: 현재 페이지 깊이(0=홈)."""
    up = "../" * depth
    return (up + (target + "/" if target else "")) or "./"


def nav(current: str | None, depth: int) -> str:
    items = [(None, "홈", "홈")] + [(k, SECTORS[k]["nav"], SECTORS[k]["nav_s"]) for k in SECTOR_ORDER]
    out = []
    for key, full, short in items:
        cur = ' aria-current="page"' if key == current else ""
        label = full if full == short else f'<span class="nl-l">{full}</span><span class="nl-s">{short}</span>'
        out.append(f'<li><a href="{href(key, depth)}"{cur}>{label}</a></li>')
    return "\n        ".join(out)


def head(title: str, desc: str, og_desc: str, path: str, depth: int) -> str:
    root = "../" * depth
    url = SITE_URL + path
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="author" content="오예준">
<meta name="theme-color" content="#1B2F55">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{og_desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}photos/r1-couv-robot.jpg">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{root}assets/fonts/NotoSansKR-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/site.css">
</head>
<body>
<a class="skip" href="#main">본문 바로가기</a>
{SPRITE}
"""


def bar(current: str | None, depth: int) -> str:
    return f"""<header class="bar">
  <div class="wrap">
    <a class="brand" href="{href(None, depth)}"><b>오예준</b><span>기술 포트폴리오</span></a>
    <nav aria-label="분야">
      <ul class="nav">
        {nav(current, depth)}
      </ul>
    </nav>
  </div>
</header>
"""


def end(thesis: str, depth: int, number: int | None) -> str:
    root = "../" * depth
    cl = f'<div class="cl" aria-hidden="true">{number}</div>' if number else ""
    head_cls = "ch-h" if number else "ch-h no-cl"
    return f"""<section class="end" aria-labelledby="end-t">
  <div class="wrap">
    <header class="{head_cls}">
      {cl}
      <div class="ttl"><h2 id="end-t">수상과 활동</h2></div>
    </header>
    <div class="end-b">
      <div class="awards2">
        <figure>
          <div class="ph paper" style="--ar: 1100 / 1416;"><img src="{root}photos/p7-award-advantech.jpg" alt="2026 Advantech Innoworks Project 대상 상장. 팀명 Co-UV, 인하대학교 총장 명의."></div>
          <figcaption><b>대상</b>2026 Advantech AIoT Innoworks · 인하대학교 총장상</figcaption>
        </figure>
        <ul class="awards">
          {AWARDS}
        </ul>
      </div>
      <div class="colophon">
        <p class="c-thesis">{thesis}</p>
        <dl>
          <dt>성명</dt><dd>오예준 · 인하대학교 전기전자공학과</dd>
          <dt>이메일</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd>
          <dt>GitHub</dt><dd><a href="{GITHUB}">github.com/ohyejun1805</a></dd>
        </dl>
      </div>
    </div>
  </div>
</section>
</main>

<footer class="foot"><div class="wrap">© 2026 오예준</div></footer>
</body>
</html>
"""


# ── 분야 페이지 ───────────────────────────────────────────
def fill_numbers(html: str, n: int) -> str:
    counters = {"F": 0, "T": 0}

    def repl(m: re.Match) -> str:
        counters[m.group(1)] += 1
        return f"{n}.{counters[m.group(1)]}"
    return re.sub(r"\{(F|T)\}", repl, html)


def fill_diagrams(html: str, eid: str) -> str:
    def repl(m: re.Match) -> str:
        svg = (SRC / "diagrams" / f"{m.group(1)}.svg").read_text(encoding="utf-8")
        return svg.replace("{id}", f"{eid}-{m.group(1)}").strip()
    return re.sub(r"\{dg:([\w-]+)\}", repl, html)


def figs_html(figs) -> str:
    if not figs:
        return ""
    cells = "".join(f'<div><b>{v}{f"<small>{u}</small>" if u else ""}</b><span>{lbl}</span></div>' for v, u, lbl in figs)
    return f'<div class="figs full" style="--n: {len(figs)};">{cells}</div>'


def entry_html(e: dict, n: int, root: str, sector: str) -> str:
    pname, pmeta = PROJECTS[e["id"]]
    meta = pmeta if e["title"] == pname else f"{pname} · {pmeta}"
    award = f'<p class="award">{e["award"]}</p>' if e.get("award") else ""
    keys = "".join(f"<li><span>{k}</span></li>" for k in e["keys"])
    media = "".join(e["media"])
    solo = "" if media else " solo"
    md = f'<div class="ch-md">{media}</div>' if media else ""
    wide = f'<div class="full">{e["wide"]}</div>' if e.get("wide") else ""
    note = f'<p class="note-s full">{e["note"]}</p>' if e.get("note") else ""
    links = "".join(
        f'<a href="{root}{SECTORS[k]["dir"]}/#{item["id"]}"><b>{SECTORS[k]["name"]}</b>{item["title"]} →</a>'
        for k in SECTOR_ORDER if k != sector for item in ENTRIES[k] if item["id"] == e["id"])
    related = f'<nav class="related full" aria-label="{pname} 관련 항목">{links}</nav>' if links else ""
    html = f"""<article class="ch" id="{e['id']}" aria-labelledby="{e['id']}-t">
  <div class="wrap">
    <header class="ch-h">
      <div class="cl" aria-hidden="true">{n}</div>
      <div class="ttl">
        <h2 id="{e['id']}-t"><span class="sr">{n} </span>{e['title']}</h2>
        <p class="meta">{meta}</p>
      </div>
      {award}
    </header>
    <p class="lead">{e['lead']}</p>
    <div class="ch-body{solo}">
      <div class="ch-tx">
        <p class="role">{e['role']}</p>
        <ol class="keys">{keys}</ol>
      </div>
      {md}
    </div>
    {wide}
    {figs_html(e.get('figs'))}
    {note}
    {related}
  </div>
</article>"""
    html = fill_diagrams(html, e["id"])
    html = fill_numbers(html, n)
    return re.sub(r"(?m)^ +$", "", html.replace("{root}", root))


def sector_page(key: str) -> str:
    s = SECTORS[key]
    depth, root = 1, "../"
    entries = ENTRIES[key]
    body = "\n\n".join(entry_html(e, i, root, key) for i, e in enumerate(entries, 1))
    toc = "\n            ".join(
        f'<li><a href="#{e["id"]}"><span class="no">{i}</span><span class="t">{e["title"]}'
        f'<small>{PROJECTS[e["id"]][0]}</small></span><span class="go" aria-hidden="true">↓</span></a></li>'
        for i, e in enumerate(entries, 1))
    stack = "\n            ".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in s["stack"])
    others = " · ".join(f'<a href="{href(k, depth)}">{SECTORS[k]["name"]}</a>' for k in SECTOR_ORDER if k != key)
    thesis_plain = s["thesis"].replace("<br>", " ")
    return (head(s["title"], s["desc"], thesis_plain, s["dir"] + "/", depth) + bar(key, depth) + f"""
<main id="main">
<section class="hero" aria-labelledby="thesis">
  <div class="wrap">
    <div class="hero-h">
      <div class="cl" aria-hidden="true">0</div>
      <div>
        <h1 id="thesis">{s["thesis"]}</h1>
      </div>
    </div>
    <div class="hero-b">
      <div>
        <p class="intro">{s["intro"]}</p>
        <section>
          <h2 class="sh">핵심 기술</h2>
          <dl class="stack">
            {stack}
          </dl>
        </section>
        <p class="also">다른 분야로 보기 · {others}</p>
      </div>
      <div>
        <section>
          <h2 class="sh h-row">프로젝트 목차 <span>{len(entries)}건</span></h2>
          <ol class="toc">
            {toc}
          </ol>
        </section>
      </div>
    </div>
  </div>
</section>

{body}

""" + end(s["thesis"], depth, len(entries) + 1))


# ── 홈 ───────────────────────────────────────────────────
def home_page() -> str:
    depth = 0
    strip = "\n      ".join(
        f'<a href="{p.replace("#", "/#")}" title="{sub}"><div class="ph" style="--ar: 4 / 3; --pos: {pos};">'
        f'<img src="photos/{src}" alt=""></div><span>{name}</span></a>'
        for src, name, sub, pos, p in STRIP)
    rows = []
    for i, key in enumerate(SECTOR_ORDER, 1):
        s = SECTORS[key]
        pid, experiment, result = s["highlight"]
        rows.append(f"""<li><a href="{href(key, depth)}#{pid}">
            <span class="no">{i:02}</span>
            <span class="f-name">{s["name"]}</span>
            <span class="f-desc">{experiment}<small>{s["keywords"]}</small></span>
            <strong>{result}</strong>
            <span class="go" aria-hidden="true">→</span>
          </a></li>""")
    fields = "\n          ".join(rows)
    by = {k: {e["id"]: e["title"] for e in ENTRIES[k]} for k in SECTOR_ORDER}
    mrows = []
    for pid in PROJECT_ORDER:
        name, meta = PROJECTS[pid]
        cells = []
        for k in SECTOR_ORDER:
            t = by[k].get(pid)
            lbl = SECTORS[k]["name"]
            cells.append(f'<td data-label="{lbl}"><a href="{href(k, depth)}#{pid}">{t}</a></td>' if t
                         else f'<td class="none" data-label="{lbl}">—</td>')
        mrows.append(f'<tr><td class="k">{name}<small>{meta}</small></td>{"".join(cells)}</tr>')
    matrix = "\n              ".join(mrows)
    th = "".join(f'<th><a href="{href(k, depth)}">{SECTORS[k]["name"]}</a></th>' for k in SECTOR_ORDER)
    return (head("오예준 기술 포트폴리오", "인하대학교 전기전자공학과 오예준. Vision, 로보틱스·자율주행, ML·AI, 공정 자동화 분야별 프로젝트 포트폴리오.",
                 HOME_THESIS.replace("<br>", " "), "", depth) + bar(None, depth) + f"""
<main id="main">
<section class="hero home" aria-labelledby="thesis">
  <div class="wrap">
    <div class="overview">
      <div>
        <p class="author">오예준 · 전기전자공학</p>
        <h1 id="thesis">{HOME_THESIS}</h1>
        <p class="intro">{HOME_INTRO}</p>
        <div class="jump"><a href="#matrix-t">프로젝트 {len(PROJECT_ORDER)}개 전체 보기 ↓</a><a href="process/">공정 자동화 →</a></div>
      </div>
      <div class="strip">
        {strip}
      </div>
    </div>
    <dl class="who who-row">
      <dt>소속</dt><dd>인하대학교 전기전자공학과 3학년 2학기 · 미래자동차공학 부전공</dd>
      <dt>이메일</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd>
      <dt>GitHub</dt><dd><a href="{GITHUB}">github.com/ohyejun1805</a></dd>
    </dl>
  </div>
</section>

<section class="sec" aria-labelledby="fields-t">
  <div class="wrap">
    <h2 class="sec-t" id="fields-t">분야별 대표 실험</h2>
    <ol class="fields">
          {fields}
    </ol>
  </div>
</section>

<section class="sec" aria-labelledby="matrix-t">
  <div class="wrap">
    <h2 class="sec-t" id="matrix-t">프로젝트 한눈에</h2>
    <p class="sec-d">프로젝트별로 구현한 기능과 검증 결과를 분야별로 정리했습니다.</p>
    <div class="matrix-wrap">
      <table class="matrix">
        <thead><tr><th>프로젝트</th>{th}</tr></thead>
        <tbody>
              {matrix}
        </tbody>
      </table>
    </div>
  </div>
</section>

""" + end(HOME_THESIS, depth, None))


def redirect_page(target: str) -> str:
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<title>이동 중 · 오예준 기술 포트폴리오</title>
<meta http-equiv="refresh" content="0; url=../{target}/">
<link rel="canonical" href="{SITE_URL}{target}/">
<meta name="robots" content="noindex">
</head><body><p><a href="../{target}/">로보틱스·자율주행 페이지로 이동</a></p></body></html>
"""


# ── 자산 ─────────────────────────────────────────────────
def redact_certificate(src: Path, dst: Path) -> None:
    """상장 사진의 학번 칸을 종이 색으로 덮는다(1100×1416 원본 기준 좌표)."""
    im = Image.open(src).convert("RGB")
    sx, sy = im.width / 1100, im.height / 1416
    box = (int(664 * sx), int(522 * sy), int(820 * sx), int(566 * sy))
    sample = im.crop((box[2] + 10, box[1], box[2] + 50, box[3])).resize((1, 1)).getpixel((0, 0))
    ImageDraw.Draw(im).rectangle(box, fill=sample)
    im.save(dst, quality=88)


def add_img_dims(html: str, out_dir: Path) -> str:
    def repl(m: re.Match) -> str:
        tag = m.group(0)
        src = re.search(r'src="([^"]+)"', tag).group(1)
        with Image.open((out_dir / src).resolve()) as im:
            w, h = im.size
        loading = "eager" if out_dir == OUT and src != "photos/p7-award-advantech.jpg" else "lazy"
        return tag[:-1] + f' width="{w}" height="{h}" loading="{loading}" decoding="async">'
    return re.sub(r"<img\b[^>]*>", repl, html)


def subset_fonts(text: str, dst: Path) -> None:
    from fontTools import subset
    chars = set(text) | {chr(c) for c in range(0x20, 0x7F)} | set("·–—→↓≈≥×−ŝΔ²")
    unicodes = ",".join(f"U+{ord(c):04X}" for c in sorted(chars) if ord(c) >= 0x20)
    used = set(re.findall(r'url\("fonts/([^"]+)"\)', (SRC / "site.css").read_text(encoding="utf-8")))
    for name in sorted(used):
        subset.main([str(FONTS / name), f"--unicodes={unicodes}", "--flavor=woff2",
                     f"--output-file={dst / name}", "--layout-features=*", "--no-hinting"])


def main() -> None:
    if OUT.exists():
        for child in OUT.iterdir():
            if child.name in {"CNAME", ".nojekyll"}:
                continue
            shutil.rmtree(child) if child.is_dir() else child.unlink()
    (OUT / "assets" / "fonts").mkdir(parents=True, exist_ok=True)
    (OUT / "photos").mkdir(exist_ok=True)
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    shutil.copy(SRC / "site.css", OUT / "assets" / "site.css")
    (OUT / "assets" / "favicon.svg").write_text(FAVICON, encoding="utf-8")

    pages = {OUT: home_page()}
    for key in SECTOR_ORDER:
        pages[OUT / SECTORS[key]["dir"]] = sector_page(key)

    used = set()
    for html in pages.values():
        used |= set(re.findall(r'photos/([\w\-.]+)', html))
    for name in sorted(used):
        if name == "p7-award-advantech.jpg":
            redact_certificate(PHOTOS / name, OUT / "photos" / name)
        else:
            shutil.copy(PHOTOS / name, OUT / "photos" / name)

    all_text = ""
    for out_dir, html in pages.items():
        out_dir.mkdir(parents=True, exist_ok=True)
        html = add_img_dims(html, out_dir)
        leftover = re.findall(r"\{(?:F|T|root|dg:[\w-]+|id)\}", html)
        if leftover:
            raise SystemExit(f"unfilled tokens in {out_dir}: {set(leftover)}")
        (out_dir / "index.html").write_text(html, encoding="utf-8")
        all_text += html
    (OUT / "driving").mkdir(exist_ok=True)
    (OUT / "driving" / "index.html").write_text(redirect_page("robotics"), encoding="utf-8")

    subset_fonts(all_text, OUT / "assets" / "fonts")
    for lic in FONTS.glob("LICENSE-*"):
        shutil.copy(lic, OUT / "assets" / "fonts" / lic.name)
    total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"built {len(pages)} pages, {len(used)} photos, {total / 1024 / 1024:.1f} MB → {OUT}")


if __name__ == "__main__":
    main()
