"""오예준 포트폴리오 웹판 빌드.

src/content.py(분야별 원고) + src/diagrams/*.svg + src/site.css → docs/ (GitHub Pages 게시 폴더)
  docs/index.html            홈: 대표 프로젝트, 분야, 로봇, 프로젝트 목록, 학력, 경험, 수상
  docs/vision/index.html     Vision
  docs/robotics/index.html   로보틱스/자율주행
  docs/ai/index.html         ML/AI
  docs/process/index.html    공정 자동화
  docs/projects/index.html     프로젝트 폴더(분야 4개)
  docs/knowledge/...         기술 지식 폴더, 분류, 노트 (knowledge.py)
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
from gallery import GALLERIES  # noqa: E402
import knowledge as K  # noqa: E402

SITE_URL = "https://ohyejun1805.github.io/"
EMAIL = "yjun1805@naver.com"
GITHUB = "https://github.com/ohyejun1805"
SECTOR_ORDER = ["vision", "robotics", "ai", "process"]
PROJECT_ORDER = ["couv", "roverx", "campus", "alm", "dispensing", "uavugv", "gigacha", "lab", "bdd", "vla"]
HOME_THESIS = "로봇 인지와 자율주행,<br>머신비전 기반 공정 제어"
HOME_INTRO = ("인하대학교 전기전자공학과 오예준입니다. 카메라 영상으로 주행 가능 영역을 분할하고, LiDAR로 구축한 지도에서 로봇의 위치를 추정합니다. "
              "접착제 도포 시뮬레이터에서는 영상으로 측정한 도포 폭을 펌프 제어에 활용했습니다.")

STRIP = [
    ("r1-couv-robot.jpg", "Co-UV 화재 순찰 로봇", "TurtleBot3, Jetson, 열화상", "50% 50%", "robotics#couv"),
    ("p2-alm-robot.jpg", "ALM 4륜 독립조향", "Livox MID-360, Nav2, STM32", "50% 40%", "robotics#alm"),
    ("r2-rover-day.jpg", "ROVER-X 모래 지형 로버", "Leo Rover, RGB-D, ESKF", "50% 65%", "robotics#roverx"),
    ("p5-hlmando-car.jpg", "HL만도 1/5 스케일카", "기가차 자율주행 동아리", "50% 80%", "robotics#gigacha"),
]

AWARDS = """<li><b>대상</b><span>2026 Advantech AIoT Innoworks<small>Co-UV 순찰 로봇, 인하대학교 총장상, 2026.12.17</small></span></li>
          <li><b>금상</b><span>에어로텍 트랙 경진대회<small>Co-UV 화재 순찰 로봇, 팀 성과, 2026.10</small></span></li>
          <li><b>장려상</b><span>2026-2 연구동향분석 포스터 경진대회<small>VLA 로봇 연구 분석, 단독</small></span></li>
          <li><b>수행</b><span>한이음 드림업(ICT멘토링)<small>캠퍼스 자율 배송 로봇, 2026.04–10</small></span></li>
          <li><b>참가</b><span>2026 대학생 AI/SW 모빌리티 경진대회<small>KATRI, THE GIGACHA, 2026.10.30–31</small></span></li>"""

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
    """current: None=홈, 'projects'(분야 페이지 포함), 'knowledge'."""
    items = [(None, "홈"), ("projects", "프로젝트"), ("knowledge", "기술 지식")]
    out = []
    for key, label in items:
        cur = ' aria-current="page"' if key == current else ""
        out.append(f'<li><a href="{href(key, depth)}"{cur}>{label}</a></li>')
    return "\n        ".join(out)


def crumbs(trail, depth: int) -> str:
    """trail: [(target 또는 None(현재), label), ...] 홈은 자동으로 앞에 붙는다."""
    parts = [f'<a href="{href(None, depth)}">홈</a>']
    for target, label in trail:
        parts.append(f'<a href="{href(target, depth)}">{label}</a>' if target is not None else f'<span aria-current="page">{label}</span>')
    return '<nav class="crumbs" aria-label="현재 위치"><ol>' + "".join(f"<li>{x}</li>" for x in parts) + "</ol></nav>"


def folder_card(link: str, name: str, count: str, items: list[str], desc: str = "") -> str:
    lis = "".join(f"<li>{x}</li>" for x in items[:5])
    more = f'<li class="more">외 {len(items) - 5}개</li>' if len(items) > 5 else ""
    d = f'<p class="f-d">{desc}</p>' if desc else ""
    return (f'<li><a class="folder" href="{link}"><span class="f-top"><b class="f-n">{name}</b>'
            f'<span class="f-c">{count}</span></span>{d}<ul class="f-items">{lis}{more}</ul>'
            f'<span class="f-go" aria-hidden="true">열기 →</span></a></li>')


def head(title: str, desc: str, og_desc: str, path: str, depth: int, katex: bool = False) -> str:
    root = "../" * depth
    kx = f'\n<link rel="stylesheet" href="{root}assets/katex/katex.min.css">' if katex else ""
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
<link rel="stylesheet" href="{root}assets/site.css">{kx}
</head>
<body>
<a class="skip" href="#main">본문 바로가기</a>
{SPRITE}
"""


def bar(current: str | None, depth: int) -> str:
    return f"""<header class="bar">
  <div class="wrap">
    <a class="brand" href="{href(None, depth)}"><b>오예준</b><span>기술 포트폴리오</span></a>
    <nav aria-label="사이트">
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
          <figcaption><b>대상</b>2026 Advantech AIoT Innoworks, 인하대학교 총장상</figcaption>
        </figure>
        <ul class="awards">
          {AWARDS}
        </ul>
      </div>
      <div class="colophon">
        <p class="c-thesis">{thesis}</p>
        <dl>
          <dt>성명</dt><dd>오예준, 인하대학교 전기전자공학과</dd>
          <dt>이메일</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd>
          <dt>GitHub</dt><dd><a href="{GITHUB}">github.com/<wbr>ohyejun1805</a></dd>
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


def gallery_html(sector, pid, root):
    items = GALLERIES.get((sector, pid))
    if not items:
        return ""
    photos = "".join(
        f'<figure><a href="{root}photos/{src}" aria-label="{title} 확대">'
        f'<img src="{root}photos/{src}" alt="{desc}"></a>'
        f'<figcaption><span class="no">그림 {{F}}</span>{title}<span class="src">{desc}</span></figcaption></figure>'
        for src, title, desc in items)
    return (f'<section class="gallery full"><h3>실험 기록 <small>{len(items)}장, 사진을 눌러 확대</small></h3>'
            f'<div class="shots">{photos}</div></section>')


def entry_html(e: dict, n: int, root: str, sector: str) -> str:
    pname, pmeta = PROJECTS[e["id"]]
    meta = pmeta if e["title"] == pname else f"{pname}, {pmeta}"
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
    {gallery_html(sector, e["id"], root)}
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
    others = ", ".join(f'<a href="{href(k, depth)}">{SECTORS[k]["name"]}</a>' for k in SECTOR_ORDER if k != key)
    thesis_plain = s["thesis"].replace("<br>", " ")
    return (head(s["title"], s["desc"], thesis_plain, s["dir"] + "/", depth) + bar("projects", depth) + f"""
<main id="main">
<section class="hero" aria-labelledby="thesis">
  <div class="wrap">
    {crumbs([("projects", "프로젝트"), (None, s["name"])], depth)}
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
        <p class="also">다른 분야로 보기, {others}</p>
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

<dialog class="viewer" aria-label="실험 사진 확대">
  <div><a target="_blank" rel="noopener">전체 해상도로 열기 ↗</a><button type="button" autofocus>닫기 ×</button></div>
  <div class="slide"></div>
  <div><button type="button" aria-label="이전 사진">←</button><p aria-live="polite"></p><button type="button" aria-label="다음 사진">→</button></div>
</dialog>
<script src="../assets/gallery.js" defer></script>
""" + end(s["thesis"], depth, len(entries) + 1))


# ── 프로젝트 폴더 ────────────────────────────────────────
def project_list(depth: int) -> str:
    by = {k: {e["id"]: e["title"] for e in ENTRIES[k]} for k in SECTOR_ORDER}
    rows = []
    for pid in PROJECT_ORDER:
        name, meta = PROJECTS[pid]
        links = "".join(f'<a href="{href(k, depth)}#{pid}"><b>{SECTORS[k]["name"]}</b>{by[k][pid]}</a>'
                        for k in SECTOR_ORDER if pid in by[k])
        rows.append(f'<li><div class="p-name"><h3>{name}</h3><p>{meta}</p></div><div class="p-links">{links}</div></li>')
    return "\n        ".join(rows)


def sector_folders(depth: int) -> str:
    return "\n      ".join(
        folder_card(href(k, depth), SECTORS[k]["name"], f"프로젝트 {len(ENTRIES[k])}개",
                    [PROJECTS[e["id"]][0] for e in ENTRIES[k]], SECTORS[k]["keywords"])
        for k in SECTOR_ORDER)


def projects_page() -> str:
    depth = 1
    return (head("프로젝트 - 오예준", "오예준의 프로젝트를 Vision, 로보틱스/자율주행, ML/AI, 공정 자동화 분야별 폴더로 정리했습니다.",
                 "분야별 프로젝트 폴더", "projects/", depth) + bar("projects", depth) + f"""
<main id="main">
<section class="hero folder-hero" aria-labelledby="pj-t">
  <div class="wrap">
    {crumbs([(None, "프로젝트")], depth)}
    <h1 id="pj-t">프로젝트</h1>
    <p class="intro">같은 프로젝트라도 분야마다 그 분야에서 한 일만 따로 정리했습니다. 지원 분야의 폴더를 열어 보세요.</p>
    <ul class="folders">
      {sector_folders(depth)}
    </ul>
  </div>
</section>

<section class="sec" aria-labelledby="list-t">
  <div class="wrap">
    <h2 class="sec-t" id="list-t">프로젝트 {len(PROJECT_ORDER)}개 전체</h2>
    <ol class="plist">
        {project_list(depth)}
    </ol>
  </div>
</section>

""" + end(HOME_THESIS, depth, None))


# ── 기술 지식 ────────────────────────────────────────────
FOLDER_NAME = {slug: name for slug, name, _ in K.FOLDERS}
FOLDER_DESC = {slug: d for slug, _, d in K.FOLDERS}
KNOW_INTRO = ("학부연구, 자율주행 동아리, 수업에서 공부하며 노션에 남긴 기록입니다. "
              "개념 정리, 알고리즘, 직접 주석을 단 코드, 논문 리뷰를 분야별 폴더로 묶었습니다.")


def light_end(depth: int) -> str:
    return f"""<section class="lite-end" aria-label="연락처">
  <div class="wrap">
    <p><b>오예준</b>, 인하대학교 전기전자공학과</p>
    <p><a href="mailto:{EMAIL}">{EMAIL}</a><a href="{GITHUB}">GitHub</a><a href="{href("projects", depth)}">프로젝트 보기</a></p>
  </div>
</section>
</main>

<footer class="foot"><div class="wrap">© 2026 오예준</div></footer>
</body>
</html>
"""


def knowledge_folders(notes: dict, depth: int, big: bool = False) -> str:
    return "\n      ".join(
        folder_card(href(f"knowledge/{k}", depth), FOLDER_NAME[k], f"노트 {len(v)}개",
                    [n["title"] for n in v], FOLDER_DESC[k])
        for k, v in notes.items())


def knowledge_index(notes: dict) -> str:
    depth = 1
    total = sum(len(v) for v in notes.values())
    return (head("기술 지식 - 오예준", "오예준이 공부한 SLAM, 자율주행 인지, 제어, 경로 계획, ROS 2 기술 노트를 폴더별로 정리했습니다.",
                 "분야별 기술 노트 폴더", "knowledge/", depth) + bar("knowledge", depth) + f"""
<main id="main">
<section class="hero folder-hero" aria-labelledby="kn-t">
  <div class="wrap">
    {crumbs([(None, "기술 지식")], depth)}
    <h1 id="kn-t">기술 지식</h1>
    <p class="intro">{KNOW_INTRO} 폴더 {len(notes)}개, 노트 {total}개입니다.</p>
    <ul class="folders">
      {knowledge_folders(notes, depth)}
    </ul>
  </div>
</section>
""" + light_end(depth))


def note_row(n: dict, depth: int) -> str:
    d = f'<span class="n-d">{n["summary"]}</span>' if n.get("summary") else ""
    link = href("knowledge/" + n["folder"] + "/" + n["slug"], depth)
    return (f'<li><a href="{link}"><span class="n-k">{n["kind"]}</span>'
            f'<span class="n-t">{n["title"]}</span>{d}<span class="go" aria-hidden="true">→</span></a></li>')


def knowledge_folder_page(key: str, notes: list) -> str:
    depth = 2
    groups: dict[str, list] = {}
    for n in notes:
        groups.setdefault(n["group"], []).append(n)
    blocks = []
    for g, ns in groups.items():
        h = f'<h2>{g}</h2>' if g else ""
        rows = "\n        ".join(note_row(n, depth) for n in ns)
        blocks.append(f'<div class="notes-g">{h}<ol class="notes">\n        {rows}\n      </ol></div>')
    name = FOLDER_NAME[key]
    return (head(f"{name} 기술 노트 - 오예준", f"{name}: {FOLDER_DESC[key]}", FOLDER_DESC[key], f"knowledge/{key}/", depth)
            + bar("knowledge", depth) + f"""
<main id="main">
<section class="hero folder-hero" aria-labelledby="kf-t">
  <div class="wrap">
    {crumbs([("knowledge", "기술 지식"), (None, name)], depth)}
    <h1 id="kf-t">{name}</h1>
    <p class="intro">{FOLDER_DESC[key]}. 노트 {len(notes)}개.</p>
  </div>
</section>
<section class="note-body">
  <div class="wrap">
      {"".join(blocks)}
  </div>
</section>
""" + light_end(depth))


def note_page(n: dict, prev: dict | None, nxt: dict | None) -> str:
    depth = 3
    key = n["folder"]
    meta = [("분류", n["kind"])]
    if n.get("source"):
        meta.append(("출처", n["source"] + " 활동"))
    if n.get("project"):
        pid = n.get("project_id", "")
        sec = next((k for k in ["robotics", "vision", "ai", "process"] if any(e["id"] == pid for e in ENTRIES[k])), None) if pid else None
        label = f'<a href="{href(sec, depth)}#{pid}">{n["project"]}</a>' if sec else n["project"]
        meta.append(("연결 프로젝트", label))
    meta_html = "".join(f"<span><b>{k}</b>{v}</span>" for k, v in meta)
    toc = ""
    flat = n["toc"]
    if len(flat) >= 3:
        toc = ('<aside class="note-toc" aria-label="이 노트의 목차"><h2>목차</h2><ol>'
               + "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in flat) + "</ol></aside>")
    nav = ""
    if prev:
        nav += f'<a class="prev" href="{href("knowledge/" + key + "/" + prev["slug"], depth)}"><small>← 이전 노트</small><span>{prev["title"]}</span></a>'
    if nxt:
        nav += f'<a class="next" href="{href("knowledge/" + key + "/" + nxt["slug"], depth)}"><small>다음 노트 →</small><span>{nxt["title"]}</span></a>'
    summary = f'<p class="intro">{n["summary"]}</p>' if n.get("summary") else ""
    return (head(f'{n["title"]} - 오예준 기술 노트', n.get("summary") or n["title"], n.get("summary") or n["title"],
                 f"knowledge/{key}/{n['slug']}/", depth, katex=True) + bar("knowledge", depth) + f"""
<main id="main">
<section class="hero folder-hero note-head" aria-labelledby="nt-t">
  <div class="wrap">
    {crumbs([("knowledge", "기술 지식"), (f"knowledge/{key}", FOLDER_NAME[key]), (None, n["title"])], depth)}
    <h1 id="nt-t">{n["title"]}</h1>
    {summary}
    <p class="note-meta">{meta_html}</p>
  </div>
</section>
<section class="note-body">
  <div class="wrap note-layout">
    <article class="prose">
{n["html"]}
    </article>
    {toc}
  </div>
  <div class="wrap"><nav class="note-nav" aria-label="같은 폴더의 노트">{nav}</nav></div>
</section>
""" + light_end(depth))


# ── 홈 ───────────────────────────────────────────────────
FEATURE_FIGS = [("9/9", "", "웨이포인트 순찰 후<br>출발점 복귀"), ("0.0277", "", "학습에 쓰지 않은 1,370구간<br>위험도 평균 절대오차"),
                ("33", "ms", "Jetson 위험도 추론<br>중앙값")]

EXPERIENCE = [
    ("학력", "인하대학교 전기전자공학과 3학년 2학기", "미래자동차공학 부전공, 2028.02 졸업 예정"),
    ("연구", "인하대학교 CORA Lab 학부연구생", "2026.01–09, 지형 분할 학습, PX4, ROS 2 드론 제어, OpenVINS 분석"),
    ("팀장", "Co-UV 화재 순찰 로봇, ALM 4륜 독립조향", "인하이브 단계 팀장, ALM 자율주행팀장"),
    ("동아리", "자율주행 동아리 THE GIGACHA", "2025.12–, HL만도 1/5 스케일카, KATRI 경진대회"),
]


TOOLS = [
    ("로봇 시스템", "ROS 2 Humble, ROS 1 Noetic, Nav2, AMCL, PX4, Gazebo, MORAI", "Co-UV 순찰, ALM 주행, 드론 Offboard 비행"),
    ("SLAM, 측위", "FAST-LIO2, RTAB-Map, ESKF, OpenVINS, ICP, FPFH", "실내 3D 지도, 센서 융합 설계, 점군 정합"),
    ("비전, 학습", "PyTorch, YOLOv8n-seg, PIDNet-S, MobileNetV3, GRU, U-Net", "주행 영역, 지형 분할, 화재 위험도, 도포 폭 측정"),
    ("배포", "ONNX Runtime, TensorRT FP16, Jetson Orin Nano", "변환 전후 출력 검증, 엣지 추론 시간 측정"),
    ("하드웨어", "Livox MID-360, RealSense D455, 열화상, STM32 UART", "센서 수집, 시간 동기화, 하위 제어기 통신"),
    ("언어, 도구", "Python, C++, Git, rosbag, RViz2, FastAPI, pytest", "기록, 재생, 시각화, 대시보드와 테스트"),
]


def home_page(notes: dict) -> str:
    depth = 0
    robots = "\n      ".join(
        f'<li><a href="{p.replace("#", "/#")}"><div class="ph" style="--ar: 4 / 5; --pos: {pos};">'
        f'<img src="photos/{src}" alt="{name}"></div><b>{name}</b><span>{sub}</span></a></li>'
        for src, name, sub, pos, p in STRIP)
    rows = []
    for key in SECTOR_ORDER:
        s = SECTORS[key]
        pid, experiment, result = s["highlight"]
        rows.append(f"""<li><a href="{href(key, depth)}#{pid}">
            <span class="f-name">{s["name"]}</span>
            <span class="f-desc">{experiment}<small>{s["keywords"]}</small></span>
            <strong>{result}</strong>
            <span class="go" aria-hidden="true">→</span>
          </a></li>""")
    fields = "\n          ".join(rows)
    by = {k: {e["id"]: e["title"] for e in ENTRIES[k]} for k in SECTOR_ORDER}
    figs = "".join(f'<div><b>{v}{f"<small>{u}</small>" if u else ""}</b><span>{t}</span></div>' for v, u, t in FEATURE_FIGS)
    feat_links = "".join(f'<a href="{href(k, depth)}#couv"><b>{SECTORS[k]["name"]}</b>{by[k]["couv"]} →</a>'
                         for k in SECTOR_ORDER if "couv" in by[k])
    tools = "\n        ".join(f"<div><dt>{k}</dt><dd><b>{v}</b><span>{d}</span></dd></div>" for k, v, d in TOOLS)
    exp = "\n        ".join(f"<div><dt>{k}</dt><dd><b>{v}</b><span>{d}</span></dd></div>" for k, v, d in EXPERIENCE)
    return (head("오예준 기술 포트폴리오", "인하대학교 전기전자공학과 오예준. Vision, 로보틱스/자율주행, ML/AI, 공정 자동화 분야별 프로젝트 포트폴리오.",
                 HOME_THESIS.replace("<br>", " "), "", depth) + bar(None, depth) + f"""
<main id="main">
<section class="hero home" aria-labelledby="thesis">
  <div class="wrap overview">
    <div class="o-text">
      <h1 id="thesis">{HOME_THESIS}</h1>
      <p class="intro">{HOME_INTRO}</p>
      <div class="jump"><a href="#folders-t">폴더로 둘러보기 ↓</a><a href="mailto:{EMAIL}">{EMAIL}</a></div>
    </div>
    <figure class="o-photo">
      <div class="ph" style="--ar: 708 / 944;"><img src="photos/r1-couv-robot.jpg" alt="Co-UV 화재 순찰 로봇 실차. TurtleBot3 구동부 위에 카메라와 센서를 얹은 노란 외피의 소형 로봇."></div>
      <figcaption>Co-UV 화재 순찰 로봇, 2026 Advantech AIoT Innoworks 대상</figcaption>
    </figure>
  </div>
</section>

<section class="sec" aria-labelledby="folders-t">
  <div class="wrap">
    <h2 class="sec-t" id="folders-t">폴더로 둘러보기</h2>
    <p class="sec-d">직접 한 프로젝트와 공부하며 정리한 기술 노트를 폴더로 나눴습니다.</p>
    <ul class="folders big">
      {folder_card(href("projects", depth), "프로젝트", f"{len(PROJECT_ORDER)}개", [SECTORS[k]["name"] + f" ({len(ENTRIES[k])})" for k in SECTOR_ORDER], "분야별로 나눈 프로젝트와 실험 결과")}
      {folder_card(href("knowledge", depth), "기술 지식", f"노트 {sum(len(v) for v in notes.values())}개", [FOLDER_NAME[k] + f" ({len(v)})" for k, v in notes.items()], "SLAM, 자율주행 인지, 제어, 경로 계획 공부 기록")}
    </ul>
  </div>
</section>

<section class="sec feature" aria-labelledby="feature-t">
  <div class="wrap">
    <h2 class="sec-t" id="feature-t">불꽃 영상에는 멈추지 않는 순찰 로봇</h2>
    <p class="sec-d">Co-UV는 정해진 경로를 순찰하다 화재를 감지하면 멈추고 관제에 알립니다. 팀장으로 Jetson, ROS 2 환경, SLAM, Nav2 순찰, RGB–열화상 정합, 위험도 모델 학습과 TensorRT 배포를 맡았습니다.</p>
    <div class="feat-b">
      <figure>
        <div class="pair">
          <div><div class="ph dark" style="--ar: 640 / 382;"><img src="photos/r1-fire-real.jpg" alt="실제 라이터 불꽃을 비춘 카메라 화면. 위험도 0.995."></div><span class="tag"><b>0.995</b>실제 라이터 불꽃</span></div>
          <div><div class="ph dark" style="--ar: 640 / 382;"><img src="photos/r1-fire-screen.jpg" alt="태블릿 화면에 띄운 불꽃 영상. 위험도 0.000."></div><span class="tag"><b>0.000</b>태블릿 화면 속 불꽃</span></div>
        </div>
        <figcaption>모양은 같아도 열이 없는 불꽃은 위험도 0으로 판단<span class="src">녹화 센서 데이터를 Jetson에서 재생해 추론</span></figcaption>
      </figure>
      <div class="figs" style="--n: 3;">{figs}</div>
    </div>
    <nav class="related" aria-label="Co-UV 분야별 기록">{feat_links}</nav>
  </div>
</section>

<section class="sec" aria-labelledby="fields-t">
  <div class="wrap">
    <h2 class="sec-t" id="fields-t">분야별 대표 실험</h2>
    <p class="sec-d">같은 프로젝트라도 분야마다 그 분야의 이야기만 따로 정리했습니다.</p>
    <ol class="fields">
          {fields}
    </ol>
  </div>
</section>

<section class="sec" aria-labelledby="robots-t">
  <div class="wrap">
    <h2 class="sec-t" id="robots-t">직접 다뤄 본 로봇</h2>
    <ul class="robots">
      {robots}
    </ul>
  </div>
</section>

<section class="sec" aria-labelledby="tools-t">
  <div class="wrap">
    <h2 class="sec-t" id="tools-t">사용해 본 도구</h2>
    <dl class="cv tools">
        {tools}
    </dl>
  </div>
</section>

<section class="sec" aria-labelledby="cv-t">
  <div class="wrap">
    <h2 class="sec-t" id="cv-t">학력과 경험</h2>
    <dl class="cv">
        {exp}
    </dl>
  </div>
</section>

""" + end(HOME_THESIS, depth, None))


def redirect_page(target: str) -> str:
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<title>이동 중, 오예준 기술 포트폴리오</title>
<meta http-equiv="refresh" content="0; url=../{target}/">
<link rel="canonical" href="{SITE_URL}{target}/">
<meta name="robots" content="noindex">
</head><body><p><a href="../{target}/">로보틱스/자율주행 페이지로 이동</a></p></body></html>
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
    chars = set(text) | {chr(c) for c in range(0x20, 0x7F)} | set(", –—→↓≈≥×−ŝΔ²")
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
    shutil.copy(SRC / "gallery.js", OUT / "assets" / "gallery.js")
    (OUT / "assets" / "favicon.svg").write_text(FAVICON, encoding="utf-8")

    notes = K.load()
    K.render_all(notes)
    K.copy_katex(OUT / "assets")
    pages = {OUT: home_page(notes), OUT / "projects": projects_page()}
    for key in SECTOR_ORDER:
        pages[OUT / SECTORS[key]["dir"]] = sector_page(key)
    kpages = {OUT / "knowledge": knowledge_index(notes)}
    for key, ns in notes.items():
        kpages[OUT / "knowledge" / key] = knowledge_folder_page(key, ns)
        for i, n in enumerate(ns):
            kpages[OUT / "knowledge" / key / n["slug"]] = note_page(n, ns[i - 1] if i else None, ns[i + 1] if i + 1 < len(ns) else None)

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
    for out_dir, html in kpages.items():  # 노트 본문의 코드에는 중괄호가 있어 토큰 검사를 하지 않는다
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(html, encoding="utf-8")
        all_text += html
    (OUT / "driving").mkdir(exist_ok=True)
    (OUT / "driving" / "index.html").write_text(redirect_page("robotics"), encoding="utf-8")

    subset_fonts(all_text, OUT / "assets" / "fonts")
    for lic in FONTS.glob("LICENSE-*"):
        shutil.copy(lic, OUT / "assets" / "fonts" / lic.name)
    total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"built {len(pages) + len(kpages)} pages ({len(kpages)} knowledge), {len(used)} photos, {total / 1024 / 1024:.1f} MB → {OUT}")


if __name__ == "__main__":
    main()
