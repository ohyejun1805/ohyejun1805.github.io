"""오예준 포트폴리오 웹판 빌드.

src/content.py(프로젝트 원고) + src/study, src/papers(노트와 논문 분석) + src/site.css, site.js → docs/

  /                                  첫 화면: 이름, 한 줄 소개, 네 갈래
  /about/                            자기소개
  /projects/                         분야 고르기
  /projects/<분야>/                   분야 안의 프로젝트
  /projects/<분야>/<프로젝트>/         프로젝트 기록
  /study/  /study/<주제>/  /study/<주제>/<노트>/
  /papers/  /papers/<논문>/
  예전 주소(/vision/, /robotics/, /ai/, /process/, /driving/, /knowledge/...)는 새 주소로 넘긴다.

실행:  python build.py
사진은 상위 폴더 photos/ 에서, 폰트는 tools/node_modules/pretendard 와 assets/fonts/ 에서 가져온다.
"""
from __future__ import annotations

import html as H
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
PRETENDARD = HERE / "tools" / "node_modules" / "pretendard"
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(HERE))
from content import ENTRIES, PROJECTS, SECTORS, VARIANTS  # noqa: E402
import edwards as E  # noqa: E402
from gallery import GALLERIES  # noqa: E402
import study as S  # noqa: E402

SITE_URL = "https://ohyejun1805.github.io/"
EMAIL = "yjun1805@naver.com"
GITHUB = "https://github.com/ohyejun1805"
UPDATED = "2026년 12월"
SECTOR_ORDER = ["vision", "robotics", "ai", "process"]
PROJECT_ORDER = ["couv", "roverx", "campus", "alm", "dispensing", "uavugv", "gigacha", "lab", "bdd", "vla"]
SECTOR_THUMB = {"vision": "p5-morai-detection.jpg", "robotics": "p2-alm-robot.jpg",
                "ai": "r1-fire-real.jpg", "process": "disp0.webp"}
SECTOR_THUMB_POS = {"robotics": "50% 30%"}

SECTIONS = [("about", "자기소개"), ("projects", "프로젝트"), ("study", "기술 공부"), ("papers", "논문 분석")]
CUR = ' aria-current="true"'

ICONS = """<svg width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute">
  <defs>
    <symbol id="i-go" viewBox="0 0 20 20"><path d="M4 10h11.5M11 5.5l4.5 4.5-4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></symbol>
    <symbol id="i-out" viewBox="0 0 20 20"><path d="M8 4.5H4.5v11h11V12M11 4.5h4.5V9M15.5 4.5 9 11" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></symbol>
    <g id="st-n"><circle r="1.85" fill="#FFFFFF"/><circle r="1.2" fill="#FFFFFF" stroke="#2443B5" stroke-width="0.6"/></g>
  </defs>
</svg>"""

FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#16181D"/><text x="16" y="22.5" text-anchor="middle" font-family="Pretendard, Malgun Gothic, sans-serif" font-weight="700" font-size="18" fill="#fff">오</text></svg>"""

# ── 자기소개 원고 ─────────────────────────────────────────
ABOUT_LEAD = ("인하대학교 전기전자공학과 3학년 오예준입니다. 미래자동차공학을 부전공하고 있습니다. "
              "로봇이 카메라와 LiDAR로 주변을 인식하고, 자기 위치를 추정하고, 그 결과로 움직이기까지의 과정에 관심이 있습니다. "
              "같은 센서와 비전, 데이터 기술로 생산 공정을 자동화하고 품질을 관리하는 스마트팩토리 분야도 함께 보고 있습니다.")
ABOUT_BODY = ("학부연구생으로 지형 분할 학습과 드론 제어를, 자율주행 동아리에서 1/5 스케일카의 인지와 실차 디버깅을 했습니다. "
              "화재 순찰 로봇 Co-UV와 4륜 독립조향 플랫폼 ALM에서는 팀장을 맡아 센서 연결부터 주행 시험까지 이끌었습니다. "
              "수치에는 시험 조건을 함께 적고, 팀원이 맡은 일은 제 성과로 쓰지 않습니다.")

INTERESTS = [
    ("로봇 인지", "카메라 영상으로 주행 가능 영역과 장애물을 찾고, RGB와 열화상처럼 서로 다른 센서를 한 좌표에 맞춥니다.", "projects/vision", "Vision 프로젝트"),
    ("SLAM과 위치 추정", "LiDAR 지도와 VIO, 오차 상태 칼만 필터로 로봇이 지금 어디에 있는지 추정합니다.", "study/slam", "SLAM 공부 노트"),
    ("자율주행 시스템 통합", "ROS 2와 Nav2로 경로를 만들고, 하위 제어기와 통신해 실제 차량을 움직입니다.", "projects/robotics", "로보틱스/자율주행 프로젝트"),
    ("공정 자동화와 품질", "접착제 도포 시뮬레이터에서 카메라로 잰 도포 폭을 펌프 제어에 쓰고, 측정 편향이 공정능력지수(Cpk) 판정을 어떻게 바꾸는지 확인했습니다. 생산기술, 공정기술, 품질관리로 이어 가고 싶습니다.", "projects/process", "공정 자동화 프로젝트"),
    ("엣지 AI 배포", "학습한 모델을 ONNX와 TensorRT로 바꿔 Jetson에서 지연 시간과 출력 오차를 확인합니다.", "projects/ai", "ML/AI 프로젝트"),
]

EDUCATION = [
    ("2021.03 – 2028.02", "인하대학교 전기전자공학과 학사", "졸업 예정, 현재 3학년 2학기, 평점 4.03 / 4.5"),
    ("2026.06 –", "미래자동차공학 부전공", "인하대학교"),
]

ACTIVITIES = [
    ("2026.06 – 12", "Co-UV 화재 순찰 로봇, 팀장", "인하이브에서 시작해 2026 Advantech AIoT Innoworks까지. ROS 2 통합, SLAM, Nav2 순찰, 위험도 모델 배포"),
    ("2026.06 – 08", "ALM 4륜 독립조향, 자율주행 팀장", "FAST-LIO2 지도, Nav2, STM32 UART 연결"),
    ("2026.04 – 10", "한이음 드림업(ICT멘토링) 수행", "캠퍼스 자율 배송 로봇, 주행 가능 영역 분할과 Costmap 융합"),
    ("2026.01 – 09", "인하대학교 CORA Lab 학부연구생", "지형 분할 학습, PX4와 ROS 2 드론 제어, OpenVINS 분석"),
    ("2025.12 –", "자율주행 동아리 THE GIGACHA", "HL만도 1/5 스케일카, 2026 대학생 AI/SW 모빌리티 경진대회(KATRI, 2026.10.30–31) 참가"),
]

AWARDS = [
    dict(rank="대상", title="2026 Advantech AIoT Innoworks", by="인하대학교 총장", date="2026.12.17",
         what="Co-UV 화재 순찰 로봇, 팀", img="p7-award-advantech.jpg", ar="1100 / 1416",
         alt="2026 Advantech Innoworks Project 대상 상장. 팀명 Co-UV, 전기전자공학부 오예준, 인하대학교 총장 명의. 학번은 가렸습니다."),
    dict(rank="금상", title="에어로텍 트랙 경진대회", by="항공우주산학융합원장", date="2026.10.29",
         what="2026 미래내일 일경험 지원사업(프로젝트형), Co-UV 화재 순찰 로봇, 4인 팀", img="p7-award-aerotech.jpg", ar="1697 / 2400",
         alt="에어로텍 트랙 경진대회 금상 상장. 참여기업 베스트모션, 이름 오예준 외 팀원(이름은 가림), 항공우주산학융합원장 명의."),
    dict(rank="장려상", title="2026학년도 2학기 연구동향분석 포스터 경진대회", by="인하대학교 정석학술정보관장", date="2026.12.18",
         what="Vision-Language-Action 기반 로봇 연구의 글로벌 동향 분석, 단독", img="p7-award-poster-cert.jpg", ar="1400 / 1980",
         alt="연구동향분석 포스터 경진대회 장려상 상장. 전기전자공학부 오예준, 인하대학교 정석학술정보관장 명의."),
]

TOOLS = [
    ("로봇 시스템", "ROS 2 Humble, ROS 1 Noetic, Nav2, AMCL, PX4, Gazebo, MORAI"),
    ("SLAM, 측위", "FAST-LIO2, RTAB-Map, ESKF, OpenVINS, ICP, FPFH"),
    ("비전, 학습", "PyTorch, YOLOv8n-seg, PIDNet-S, MobileNetV3, GRU, U-Net"),
    ("배포", "ONNX Runtime, TensorRT FP16, Jetson Orin Nano"),
    ("하드웨어", "Livox MID-360, RealSense D455, 열화상 카메라, STM32 UART"),
    ("언어, 도구", "Python, C++, Git, rosbag, RViz2, FastAPI, pytest"),
]

# 예전 기술 지식 노트 주소 → 새 주제
OLD_KNOWLEDGE = {
    "basics": ["deep-learning", "python"], "control": ["double-pid", "kalman-filter", "quaternion", "single-pid"],
    "papers": ["class-ab-amplifier", "hitpr", "lift-splat-shoot"],
    "planning": ["rrt-code", "rrt-lecture", "rrt-star-code", "rrt-star-px4"],
    "ros": ["drone-terms", "px4-offboard", "ros2-intro", "ros2-master"],
    "slam": ["motion-sensor-model", "openvins-propagator", "openvins-state-cpp", "openvins-state-h",
             "openvins-viomanager-structure", "openvins-viomanager", "scan-context", "vio"],
    "tracking": ["ekf-ctrv", "hungarian", "kd-tree", "l-shape-fitting"],
    "vision": ["camera-lidar-calibration", "klt", "reject-with-f"],
}


# ── 공통 조각 ─────────────────────────────────────────────
def rel(target: str | None, depth: int) -> str:
    """target: None=첫 화면, 'projects/vision' 같은 경로. depth: 현재 페이지 깊이."""
    up = "../" * depth
    return (up + (target.strip("/") + "/" if target else "")) or "./"


def vt(name: str) -> str:
    return f' style="view-transition-name: {name}"'


def go_icon() -> str:
    return '<svg class="i-go" aria-hidden="true"><use href="#i-go"/></svg>'


def esc(s: str) -> str:
    return H.escape(s, quote=True)


def plain(s: str) -> str:
    return re.sub(r"<[^>]+>", "", s).replace("&nbsp;", " ")


def masthead(trail: list, depth: int, section: str | None, closed: bool = False) -> str:
    """trail: [(경로, 이름, 전환 이름), ...] 현재 페이지보다 위 단계만. 첫 화면은 자동으로 앞에 붙는다.
    closed면 이름은 링크 없이 두고 사이트 메뉴를 그리지 않는다."""
    parts = ['<span class="tr-name">오예준</span>' if closed else f'<a href="{rel(None, depth)}"{vt("vt-home")}>오예준</a>']
    for target, label, name in trail:
        style = vt(name) if name else ""
        parts.append(f'<a href="{rel(target, depth)}"{style}>{label}</a>')
    sep = '<span class="tr-sep" aria-hidden="true">/</span>'
    links = []
    for k, label in ([] if closed else SECTIONS):
        cur = CUR if k == section else ""
        links.append(f'<a href="{rel(k, depth)}"{cur}>{label}</a>')
    return f"""<header class="mast">
  <div class="page mast-in">
    <nav class="trail" aria-label="현재 위치">{sep.join(parts)}</nav>
    <nav class="sections" aria-label="사이트">{"".join(links)}</nav>
  </div>
</header>"""


def footer(depth: int, nav: bool = True) -> str:
    nav_html = ""
    if nav:
        links = "".join(f'<a href="{rel(k, depth)}">{label}</a>' for k, label in SECTIONS)
        nav_html = f'<nav class="foot-nav" aria-label="사이트 아래 메뉴">{links}</nav>'
    return f"""<footer class="foot">
  <div class="page foot-in">
    <p class="foot-name">오예준<span>인하대학교 전기전자공학과</span></p>
    <p class="foot-links"><a href="mailto:{EMAIL}">{EMAIL}</a><a href="{GITHUB}">GitHub</a></p>
    {nav_html}
  </div>
</footer>"""


VIEWER = """<dialog class="viewer" aria-label="사진 크게 보기">
  <div class="v-top"><p aria-live="polite"></p><button type="button" class="v-close">닫기</button></div>
  <div class="v-slide"><img alt=""></div>
  <div class="v-nav"><button type="button" class="v-prev">이전</button><a class="v-open" target="_blank" rel="noopener">원본 열기</a><button type="button" class="v-next">다음</button></div>
</dialog>"""


def shell(*, title: str, desc: str, path: str, depth: int, body: str, trail: list | None = None,
          section: str | None = None, katex: bool = False, cls: str = "", viewer: bool = False,
          closed: bool = False) -> str:
    """closed: 지원처 사본. 위아래 사이트 메뉴를 빼서 사본 밖으로 나가는 링크를 두지 않는다."""
    root = "../" * depth
    kx = f'\n<link rel="stylesheet" href="{root}assets/katex/katex.min.css">' if katex else ""
    url = SITE_URL + path
    mast = masthead(trail, depth, section, closed) if trail is not None else ""
    view = VIEWER if viewer else ""
    foot = footer(depth, nav=trail is not None and not closed)
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{esc(desc)}">
<meta name="author" content="오예준">
<meta name="theme-color" content="#FFFFFF">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}photos/r1-couv-robot.jpg">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{root}assets/fonts/pretendard.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/site.css">{kx}
<script src="{root}assets/site.js" defer></script>
</head>
<body class="{cls}">
<a class="skip" href="#main">본문 바로가기</a>
{ICONS}
{mast}
<main id="main">
{body}
</main>
{foot}
{view}
</body>
</html>
"""


def title_block(h1: str, name: str, abstract: str = "", byline: list | None = None) -> str:
    ab = f'\n  <p class="abstract">{abstract}</p>' if abstract else ""
    by = ""
    if byline:
        cells = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in byline if v)
        by = f'\n  <dl class="byline">{cells}</dl>'
    return f'<header class="tb">\n  <h1><span class="vt"{vt(name)}>{h1}</span></h1>{ab}{by}\n</header>'


def row(link: str, title: str, name: str, *, desc: str = "", meta: str = "", count: str = "",
        thumb: str | None = None, pos: str = "50% 50%", root: str = "", extra: str = "") -> str:
    m = f'<span class="row-m">{meta}</span>' if meta else ""
    d = f'<span class="row-d">{desc}</span>' if desc else ""
    n = f'<span class="row-n">{count}</span>' if count else ""
    img = (f'<span class="row-img"><img src="{root}photos/{thumb}" alt="" style="object-position: {pos}"></span>'
           if thumb else "")
    cls = "row has-img" if thumb else "row"
    return (f'<li><a class="{cls}" href="{link}"><span class="row-main"><span class="row-t"><span class="vt"{vt(name)}>{title}</span></span>'
            f'{m}{d}{extra}</span>{n}{img}{go_icon()}</a></li>')


# ── 첫 화면 ───────────────────────────────────────────────
def home_page(notes: dict, papers: list) -> str:
    total_notes = sum(len(v) for v in notes.values())
    short_topics = ["SLAM", "LiDAR 추적", "비전", "제어", "경로 계획", "ROS 2"]
    paper_names = ", ".join(p.get("short") or p["title"] for p in papers) or "논문 분석"
    rows = "\n      ".join([
        row("about/", "자기소개", "vt-about", desc="관심 분야, 수상, 활동, 학력"),
        row("projects/", "프로젝트", "vt-projects", desc=", ".join(SECTORS[k]["name"] for k in SECTOR_ORDER), count=f"{len(PROJECT_ORDER)}개"),
        row("study/", "기술 공부", "vt-study", desc=", ".join(short_topics), count=f"노트 {total_notes}편"),
        row("papers/", "논문 분석", "vt-papers", desc=paper_names, count=f"{len(papers)}편"),
    ])
    home_vt = vt("vt-home")
    body = f"""<div class="page home">
  <header class="home-tb">
    <h1 class="home-name"><span class="vt"{home_vt}>오예준</span></h1>
    <p class="home-line">로봇이 보고 판단하고 움직이는 기술, 그리고 그 기술로 공장을 더 정확하게 돌리는 일에 관심이 있습니다.</p>
    <dl class="byline">
      <div><dt>소속</dt><dd>인하대학교 전기전자공학과 3학년</dd></div>
      <div><dt>관심 분야</dt><dd>Vision, 로보틱스, 자율주행, ML/AI</dd></div>
      <div><dt>제조 분야</dt><dd>스마트팩토리 공정 자동화, 생산기술, 공정기술, 품질관리</dd></div>
      <div><dt>연락처</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
      <div><dt>갱신</dt><dd>{UPDATED}</dd></div>
    </dl>
  </header>
  <nav class="home-nav" aria-label="차례">
    <ol class="contents home-contents">
      {rows}
    </ol>
  </nav>
</div>"""
    return shell(title="오예준 포트폴리오", path="", depth=0, body=body, cls="is-home",
                 desc="인하대학교 전기전자공학과 오예준. 자기소개, 분야별 프로젝트, 기술 공부 노트, 논문 분석.")


# ── 자기소개 ──────────────────────────────────────────────
def about_page() -> str:
    depth, root = 1, "../"
    interests = "".join(
        f'<div><dt>{t}</dt><dd><p>{d}</p><a class="more" href="{rel(link, depth)}">{label}{go_icon()}</a></dd></div>'
        for t, d, link, label in INTERESTS)
    edu = "".join(f'<div><dt>{p}</dt><dd><b>{t}</b><span>{d}</span></dd></div>' for p, t, d in EDUCATION)
    act = "".join(f'<div><dt>{p}</dt><dd><b>{t}</b><span>{d}</span></dd></div>' for p, t, d in ACTIVITIES)
    certs = []
    awards = []
    for a in AWARDS:
        certs.append(f'<figure class="cert"><a class="zoom" href="{root}photos/{a["img"]}"><span class="cert-img" style="--ar: {a["ar"]}">'
                     f'<img src="{root}photos/{a["img"]}" alt="{esc(a["alt"])}"></span></a>'
                     f'<figcaption><b>{a["rank"]}</b>{a["title"]}</figcaption></figure>')
        awards.append(f'<div><dt>{a["date"]}</dt><dd><b>{a["rank"]}, {a["title"]}</b><span>{a["what"]}. {a["by"]}</span></dd></div>')
    tools = "".join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in TOOLS)
    body = f"""<article class="page doc about">
{title_block("자기소개", "vt-about")}
<section class="about-intro" aria-label="소개">
  <figure class="portrait"><img src="{root}photos/oh-yejun.jpg" alt="오예준 증명사진. 검은 정장에 넥타이를 맨 모습."></figure>
  <div class="about-text">
    <p class="about-lead">{ABOUT_LEAD}</p>
    <p>{ABOUT_BODY}</p>
    <dl class="facts">
      <div><dt>학교</dt><dd>인하대학교 전기전자공학과</dd></div>
      <div><dt>부전공</dt><dd>미래자동차공학</dd></div>
      <div><dt>학점</dt><dd>4.03 / 4.5</dd></div>
      <div><dt>졸업 예정</dt><dd>2028년 2월</dd></div>
      <div><dt>이메일</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
      <div><dt>GitHub</dt><dd><a href="{GITHUB}">ohyejun1805</a></dd></div>
    </dl>
  </div>
</section>

<section class="sec" aria-labelledby="ab-int">
  <h2 id="ab-int">관심 분야</h2>
  <dl class="list list-int">{interests}</dl>
</section>

<section class="sec" aria-labelledby="ab-awd">
  <h2 id="ab-awd">수상</h2>
  <div class="certs" data-group>{"".join(certs)}</div>
  <dl class="list">{"".join(awards)}</dl>
</section>

<section class="sec" aria-labelledby="ab-act">
  <h2 id="ab-act">활동</h2>
  <dl class="list">{act}</dl>
</section>

<section class="sec" aria-labelledby="ab-edu">
  <h2 id="ab-edu">학력</h2>
  <dl class="list">{edu}</dl>
</section>

<section class="sec" aria-labelledby="ab-tool">
  <h2 id="ab-tool">다뤄 본 도구</h2>
  <dl class="list list-tools">{tools}</dl>
</section>
</article>"""
    return shell(title="자기소개 - 오예준", path="about/", depth=depth, body=body, trail=[], section="about", viewer=True,
                 desc="오예준 자기소개. 관심 분야, 수상, 활동, 학력, 다뤄 본 도구.")


# ── 프로젝트 ──────────────────────────────────────────────
def fill_numbers(html: str) -> str:
    counters = {"F": 0, "T": 0}

    def repl(m: re.Match) -> str:
        counters[m.group(1)] += 1
        return str(counters[m.group(1)])
    return re.sub(r"\{(F|T)\}", repl, html)


def fill_diagrams(html: str, eid: str) -> str:
    def repl(m: re.Match) -> str:
        svg = (SRC / "diagrams" / f"{m.group(1)}.svg").read_text(encoding="utf-8")
        return svg.replace("{id}", f"{eid}-{m.group(1)}").strip()
    return re.sub(r"\{dg:([\w-]+)\}", repl, html)


def entry_thumb(key: str, e: dict) -> tuple[str | None, str]:
    media = "".join(e.get("media") or [])
    m = re.search(r'photos/([\w\-.]+)"', media)
    if m:
        pos = re.search(r"--pos: ([^;\"]+)", media[max(0, m.start() - 200):m.start()])
        return m.group(1), (pos.group(1) if pos else "50% 50%")
    g = GALLERIES.get((key, e["id"]))
    if g:
        return g[0][0], "50% 50%"
    return None, "50% 50%"


def projects_index() -> str:
    depth, root = 1, "../"
    rows = "\n  ".join(
        row(f'{k}/', SECTORS[k]["name"], f"vt-sec-{k}", desc=SECTORS[k]["desc"], count=f"{len(ENTRIES[k])}개",
            thumb=SECTOR_THUMB[k], pos=SECTOR_THUMB_POS.get(k, "50% 50%"), root=root)
        for k in SECTOR_ORDER)
    tb = title_block("프로젝트", "vt-projects",
                     "같은 프로젝트라도 분야마다 그 분야에서 한 일만 따로 정리했습니다. 지원 직무와 가까운 분야부터 보세요.",
                     [("프로젝트", f"{len(PROJECT_ORDER)}개"), ("분야", "4개"), ("기간", "2025.12 – 2026.12")])
    body = f"""<div class="page doc">
{tb}
<ol class="contents contents-img">
  {rows}
</ol>
</div>"""
    return shell(title="프로젝트 - 오예준", path="projects/", depth=depth, body=body, trail=[], section="projects",
                 desc="오예준의 프로젝트를 Vision, 로보틱스/자율주행, ML/AI, 공정 자동화 분야로 나눠 정리했습니다.")


def variant_entries(v: dict) -> list[dict]:
    """지원처 사본의 프로젝트 목록: 정한 순서대로, 프로젝트별 덮어쓰기를 적용한 복사본."""
    by_id = {e["id"]: e for e in ENTRIES[v["sector"]]}
    assert sorted(v["order"]) == sorted(by_id), "variant order must list every project of its sector once"
    return [{**by_id[i], **v.get("overrides", {}).get(i, {})} for i in v["order"]]


def sector_page(key: str, entries: list[dict] | None = None, path: str | None = None, highlight: bool = True,
                sector_over: dict | None = None) -> str:
    """entries와 path를 주면 지원처별 사본(사이트에 링크하지 않는 주소)을 만든다. sector_over는 분야 소개 문구를 바꾼다."""
    s = {**SECTORS[key], **(sector_over or {})}
    depth, root = 2, "../../"
    entries = entries or ENTRIES[key]
    rows = []
    for e in entries:
        pname, pmeta = e.get("proj") or PROJECTS[e["id"]]
        meta = pmeta if e["title"] == pname else f"{pname}, {pmeta}"
        thumb, pos = entry_thumb(key, e)
        award = f'<span class="row-a">수상: {e["award"]}</span>' if e.get("award") else ""
        rows.append(row(f'{e["id"]}/', e["title"], f'vt-p-{key}-{e["id"]}', meta=meta, desc=plain(e["lead"]),
                        thumb=thumb, pos=pos, root=root, extra=award))
    pid, experiment, result = s["highlight"]
    stack = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in s["stack"])
    others = "".join(f'<a href="{rel("projects/" + k, depth)}">{SECTORS[k]["name"]}</a>' for k in SECTOR_ORDER if k != key)
    facts = [("프로젝트", f"{len(entries)}개")]
    if highlight:
        facts.append(("대표 결과", f"{experiment}, <b>{result}</b>"))
    facts.append(("주요 기술", s["keywords"]))
    tb = title_block(s["name"], f"vt-sec-{key}", s["intro"], facts)
    body = f"""<div class="page doc">
{tb}
<ol class="contents contents-img">
  {"".join(rows)}
</ol>
<section class="sec sec-tight" aria-labelledby="st-t">
  <h2 id="st-t">이 분야에서 쓴 기술</h2>
  <dl class="list list-tools">{stack}</dl>
</section>
{"" if path else f'<nav class="also" aria-label="다른 분야"><span>다른 분야</span>{others}</nav>'}
</div>"""
    return shell(title=s["title"], path=path or f"projects/{key}/", depth=depth, body=body,
                 trail=[] if path else [("projects", "프로젝트", "vt-projects")], section="projects", desc=s["desc"],
                 closed=bool(path))


def outcomes_html(items) -> str:
    rows = "".join(f"<div><dt>{h}</dt><dd>{d}</dd></div>" for h, d in items)
    return (f'<section class="sec sec-tight" aria-labelledby="rs-t"><h2 id="rs-t">주요 결과</h2>'
            f'<dl class="results results-text">{rows}</dl></section>')


def results_html(figs) -> str:
    if not figs:
        return ""
    rows = []
    for v, u, lbl in figs:
        unit = f"<small>{u}</small>" if u else ""
        if "<br>" in lbl:
            a, b = lbl.split("<br>", 1)
            lbl = f"{a}<span>{b}</span>"
        rows.append(f"<div><dt>{v}{unit}</dt><dd>{lbl}</dd></div>")
    return (f'<section class="sec sec-tight" aria-labelledby="rs-t"><h2 id="rs-t">주요 결과</h2>'
            f'<dl class="results">{"".join(rows)}</dl></section>')


def gallery_html(key: str, pid: str, root: str, items=None) -> str:
    """items를 주면(지원처 사본의 덮어쓰기) 기본 갤러리 대신 그것을 쓴다."""
    items = items or GALLERIES.get((key, pid))
    if not items:
        return ""
    shots = "".join(
        f'<figure><a class="zoom" href="{root}photos/{src}"><img src="{root}photos/{src}" alt="{esc(desc)}"></a>'
        f'<figcaption><b>{title}</b>{desc}</figcaption></figure>' for src, title, desc in items)
    return (f'<section class="sec" aria-labelledby="g-t"><h2 id="g-t">실험 기록</h2>'
            f'<p class="sec-note">사진을 누르면 크게 볼 수 있습니다.</p><div class="shots" data-group>{shots}</div></section>')


def pn_nav(prev, nxt, label: str) -> str:
    if not prev and not nxt:
        return ""
    out = ""
    if prev:
        out += f'<a class="pn-prev" href="{prev[0]}"><small>이전</small><span>{prev[1]}</span></a>'
    else:
        out += "<span></span>"
    if nxt:
        out += f'<a class="pn-next" href="{nxt[0]}"><small>다음</small><span>{nxt[1]}</span></a>'
    return f'<nav class="pn" aria-label="{label}">{out}</nav>'


def project_page(key: str, i: int, entries: list[dict] | None = None, base: str | None = None) -> str:
    """base: 지원처 사본의 분야 경로(예: projects/vacatio). 사본에서는 다른 분야로 나가는 링크를 두지 않는다."""
    s = SECTORS[key]
    entries = entries or ENTRIES[key]
    base = base or f"projects/{key}"
    closed = base != f"projects/{key}"
    e = entries[i]
    pid = e["id"]
    depth, root = 3, "../../../"
    pname, pmeta = e.get("proj") or PROJECTS[pid]
    keys = "".join(f"<li>{k}</li>" for k in e["keys"])
    media = "".join(e.get("media") or [])
    wide = e.get("wide") or ""
    note = f'<p class="cond"><b>조건</b>{e["note"]}</p>' if e.get("note") else ""
    related = []
    for k in SECTOR_ORDER:
        if k == key or base != f"projects/{key}":
            continue
        for item in ENTRIES[k]:
            if item["id"] == pid:
                link = rel(f"projects/{k}/{pid}", depth)
                related.append(f'<li><a href="{link}"><span>{SECTORS[k]["name"]}</span><b>{item["title"]}</b>{go_icon()}</a></li>')
    rel_html = (f'<section class="sec sec-tight" aria-labelledby="rl-t"><h2 id="rl-t">같은 프로젝트, 다른 분야</h2>'
                f'<ul class="related">{"".join(related)}</ul></section>') if related else ""
    prev_e = entries[i - 1] if i > 0 else None
    next_e = entries[i + 1] if i + 1 < len(entries) else None
    prev = (rel(f"{base}/{prev_e['id']}", depth), prev_e["title"]) if prev_e else None
    nxt = (rel(f"{base}/{next_e['id']}", depth), next_e["title"]) if next_e else None
    pn = pn_nav(prev, nxt, f"{s['name']}의 다른 프로젝트")
    byline = [("프로젝트", pname), ("활동", pmeta), ("분야", s["name"])]
    if e.get("award"):
        byline.append(("수상", e["award"]))
    tb = title_block(e["title"], f"vt-p-{key}-{pid}", e["lead"], byline)
    media_html = f'<div class="media">{media}</div>' if media else ""
    wide_html = f'<div class="media">{wide}</div>' if wide else ""
    body = f"""<article class="page doc project">
{tb}
{media_html}
{outcomes_html(e["outcomes"]) if e.get("outcomes") else results_html(e.get("figs"))}
<section class="sec sec-tight" aria-labelledby="rl-role">
  <h2 id="rl-role">맡은 일</h2>
  <p class="measure">{e["role"]}</p>
  <ul class="keys measure">{keys}</ul>
</section>
{wide_html}
{note}
{gallery_html(key, pid, root, e.get("gallery"))}
{rel_html}
{pn}
</article>"""
    body = fill_numbers(fill_diagrams(body, pid)).replace("{root}", root)
    body = re.sub(r"\n\s*\n", "\n", body)
    return shell(title=f'{e["title"]} - 오예준', path=f"{base}/{pid}/", depth=depth, body=body,
                 trail=([(base, s["name"], f"vt-sec-{key}")] if closed else
                        [("projects", "프로젝트", "vt-projects"), (base, s["name"], f"vt-sec-{key}")]), closed=closed,
                 section="projects", viewer=True, desc=plain(e["lead"]))


# ── 에드워드코리아 제품Test 지원 사본 ─────────────────────────
def edwards_steps(p: dict) -> str:
    """문제 → 시험 조건 → 측정 방법 → 결과 → 원인 분석 → 한계와 다음에 할 일. 결과 자리에 그림과 수치를 둔다."""
    out = []
    for n, (h, body) in enumerate(p["steps"]):
        hid = f"st-{n}"
        if body == "media":
            media = "".join(m.replace("{LIDAR_CHART}", E.lidar_chart()) for m in p["media"])
            out.append(f'<section class="sec sec-tight" aria-labelledby="{hid}"><h2 id="{hid}">{h}</h2>'
                       f'<div class="media media-first">{media}</div></section>')
            continue
        paras = body if isinstance(body, list) else [body]
        if len(paras) == 1:
            inner = f'<p class="measure">{paras[0]}</p>'
        else:
            inner = '<ul class="keys measure">' + "".join(f"<li>{x}</li>" for x in paras) + "</ul>"
        extra = p.get("extra_media", {}).get(h, "")
        extra_html = f'<div class="media">{extra}</div>' if extra else ""
        out.append(f'<section class="sec sec-tight" aria-labelledby="{hid}"><h2 id="{hid}">{h}</h2>{inner}{extra_html}</section>')
    return "\n".join(out)


def edwards_project(i: int) -> str:
    p = E.PROJECTS[i]
    base = f"projects/{E.SLUG}"
    depth, root = 3, "../../../"
    sim = ('<p class="notice"><b>시뮬레이션</b>이 프로젝트의 모든 수치는 가상 설비 시뮬레이션 결과입니다. '
           '실제 진공펌프나 실제 설비로 시험한 결과가 아닙니다.</p>') if p.get("sim") else ""
    need = f'<p class="need">{p["need"]}</p>' if p.get("need") else ""
    prev_p = E.PROJECTS[i - 1] if i > 0 else None
    next_p = E.PROJECTS[i + 1] if i + 1 < len(E.PROJECTS) else None
    pn = pn_nav((rel(f"{base}/{prev_p['id']}", depth), prev_p["title"]) if prev_p else None,
                (rel(f"{base}/{next_p['id']}", depth), next_p["title"]) if next_p else None, "다른 대표 프로젝트")
    tb = title_block(p["title"], f"vt-e-{p['id']}", p["lead"], [("프로젝트", p["project"]), ("기간", p["period"])])
    body = f"""<article class="page doc project">
{tb}
{sim}
{results_html(p["figs"])}
{edwards_steps(p)}
{need}
{gallery_html("", "", root, p.get("gallery")) if p.get("gallery") else ""}
{pn}
</article>"""
    body = fill_numbers(body).replace("{root}", root)
    body = re.sub(r"\n\s*\n", "\n", body)
    return shell(title=f'{p["title"]} - 오예준', path=f"{base}/{p['id']}/", depth=depth, body=body,
                 trail=[(base, "제품 시험 포트폴리오", "vt-e-home")], closed=True, viewer=True, desc=plain(p["lead"]))


def unit_nb(s: str) -> str:
    """숫자와 단위가 줄 끝에서 갈라지지 않게 붙인다."""
    return re.sub(r"(\d) (mm|cm|m|°C)", r"\1&nbsp;\2", s)


def edwards_home() -> str:
    depth, root = 2, "../../"
    by_id = {p["id"]: p for p in E.PROJECTS}
    figs = []
    for v, u, lbl, pid in E.HERO["figs"]:
        a, b = lbl.split("<br>", 1)
        unit = f"<small>{u}</small>" if u else ""
        figs.append(f'<div><dt>{v}{unit}</dt><dd><a href="{pid}/">{a}</a><span>{b}</span></dd></div>')
    mapping = "".join(
        f'<li><h3>{job}</h3><dl class="flow">{"".join(f"<div><dt>{k}</dt><dd>{unit_nb(v)}</dd></div>" for k, v in flow)}</dl>'
        f'<a class="more" href="{pid}/">{by_id[pid]["title"]}{go_icon()}</a></li>'
        for job, pid, flow in E.MAPPING)
    rows = []
    for p in E.PROJECTS:
        thumb, pos = p["thumb"] if p.get("thumb") else (None, "50% 50%")
        sim = '<span class="row-a">시뮬레이션</span>' if p.get("sim") else ""
        rows.append(row(f'{p["id"]}/', p["title"], f"vt-e-{p['id']}", meta=f'{p["project"]}, {p["period"]}',
                        desc=p["lead"], thumb=thumb, pos=pos, root=root, extra=sim))
    others = "".join(f'<div><dt>{t}<span>{m}</span></dt><dd>{d}</dd></div>' for t, m, d in E.OTHERS)
    skills = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in E.SKILLS)
    awards = "".join(f'<div><dt>{d}</dt><dd><b>{t}</b><span>{w}</span></dd></div>' for d, t, w in E.AWARDS)
    by = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in E.HERO["byline"])
    body = f"""<div class="page doc edw">
<header class="tb">
  <h1><span class="vt"{vt("vt-e-home")}>오예준</span></h1>
  <p class="abstract">{E.HERO["line"]}</p>
  <dl class="byline">{by}<div><dt>연락처</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a>, <a href="{GITHUB}">GitHub</a></dd></div></dl>
</header>
<section class="sec sec-tight sec-first" aria-labelledby="e-fig">
  <h2 id="e-fig">핵심 수치</h2>
  <dl class="results">{"".join(figs)}</dl>
</section>
<section class="sec" aria-labelledby="e-map">
  <h2 id="e-map">직무 관련 경험</h2>
  <ul class="stories">{mapping}</ul>
</section>
<section class="sec" aria-labelledby="e-proj">
  <h2 id="e-proj">대표 프로젝트</h2>
  <ol class="contents contents-img">{"".join(rows)}</ol>
</section>
<section class="sec" aria-labelledby="e-oth">
  <h2 id="e-oth">기타 프로젝트</h2>
  <dl class="list list-int list-oth">{others}</dl>
</section>
<section class="sec" aria-labelledby="e-sk">
  <h2 id="e-sk">기술</h2>
  <dl class="list list-tools">{skills}</dl>
</section>
<section class="sec" aria-labelledby="e-aw">
  <h2 id="e-aw">수상</h2>
  <dl class="list">{awards}</dl>
</section>
<section class="sec" aria-labelledby="e-en">
  <h2 id="e-en">영어</h2>
  <p class="measure">{E.ENGLISH}</p>
</section>
</div>"""
    body = re.sub(r"\n\s*\n", "\n", body)
    return shell(title=E.HERO["title"], path=f"projects/{E.SLUG}/", depth=depth, body=body, trail=[], closed=True,
                 desc=E.HERO["desc"])


# ── 기술 공부 ─────────────────────────────────────────────
def study_index(notes: dict) -> str:
    depth = 1
    total = sum(len(v) for v in notes.values())
    rows = []
    for k, v in notes.items():
        desc = ", ".join(n["title"] for n in v[:4]) + (" 외" if len(v) > 4 else "")
        rows.append(row(f"{k}/", S.TOPIC_NAME[k], f"vt-topic-{k}", desc=desc, count=f"{len(v)}편"))
    sources = sorted({n["source"] for v in notes.values() for n in v if n.get("source")})
    tb = title_block("기술 공부", "vt-study",
                     "학부연구, 자율주행 동아리, 수업에서 공부한 내용을 주제별로 다시 정리했습니다. "
                     "노트마다 무엇을 하려고 공부했고 어디에 썼는지 함께 적었습니다.",
                     [("노트", f"{total}편"), ("주제", f"{len(notes)}개"), ("출처", ", ".join(sources) or "개인 공부")])
    body = f"""<div class="page doc">
{tb}
<ol class="contents">
  {"".join(rows)}
</ol>
</div>"""
    return shell(title="기술 공부 - 오예준", path="study/", depth=depth, body=body, trail=[], section="study",
                 desc="오예준이 공부한 SLAM, LiDAR 추적, 비전, 제어, 경로 계획, ROS 2 노트를 주제별로 정리했습니다.")


def note_meta(n: dict) -> str:
    return ", ".join(b for b in (n.get("kind"), n.get("source")) if b)


def topic_page(key: str, ns: list) -> str:
    depth = 2
    groups: dict[str, list] = {}
    for n in ns:
        groups.setdefault(n.get("group", ""), []).append(n)
    blocks = []
    for g, items in groups.items():
        h = f'<h2 class="group-h">{g}</h2>' if g else ""
        rows = "".join(row(f'{n["slug"]}/', n["title"], f'vt-note-{key}-{n["slug"]}', meta=note_meta(n), desc=n.get("summary", ""))
                       for n in items)
        blocks.append(f'{h}<ol class="contents">{rows}</ol>')
    tb = title_block(S.TOPIC_NAME[key], f"vt-topic-{key}", S.TOPIC_DESC[key], [("노트", f"{len(ns)}편")])
    body = f"""<div class="page doc">
{tb}
{"".join(blocks)}
</div>"""
    return shell(title=f"{S.TOPIC_NAME[key]} - 오예준 기술 공부", path=f"study/{key}/", depth=depth, body=body,
                 trail=[("study", "기술 공부", "vt-study")], section="study", desc=S.TOPIC_DESC[key])


def project_link(pid: str, depth: int) -> str:
    if not pid or pid not in PROJECTS:
        return ""
    sec = next((k for k in ["robotics", "vision", "ai", "process"] if any(e["id"] == pid for e in ENTRIES[k])), None)
    name = PROJECTS[pid][0]
    return f'<a href="{rel(f"projects/{sec}/{pid}", depth)}">{name}</a>' if sec else name


def toc_html(toc: list) -> str:
    if len(toc) < 3:
        return ""
    items = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc)
    return f'<aside class="toc" aria-labelledby="toc-t"><h2 id="toc-t">이 글의 차례</h2><ol>{items}</ol></aside>'


def reading(doc: dict) -> str:
    toc = toc_html(doc["toc"])
    cls = "read has-toc" if toc else "read"
    return f"""<div class="{cls}">
  <div class="prose" data-group>
{doc["html"]}
  </div>
  {toc}
</div>"""


def note_page(n: dict, prev: dict | None, nxt: dict | None) -> str:
    depth = 3
    key = n["topic"]
    byline = [("분류", n.get("kind")), ("출처", n.get("source")), ("연결 프로젝트", project_link(n.get("project_id", ""), depth)),
              ("핵심어", n.get("keywords"))]
    p = (rel(f"study/{key}/{prev['slug']}", depth), prev["title"]) if prev else None
    q = (rel(f"study/{key}/{nxt['slug']}", depth), nxt["title"]) if nxt else None
    pn = pn_nav(p, q, f"{S.TOPIC_NAME[key]}의 다른 노트")
    tb = title_block(n["title"], f'vt-note-{key}-{n["slug"]}', n.get("summary", ""), byline)
    body = f"""<article class="page doc note">
{tb}
{reading(n)}
{pn}
</article>"""
    return shell(title=f'{n["title"]} - 오예준 기술 공부', path=f"study/{key}/{n['slug']}/", depth=depth, body=body,
                 trail=[("study", "기술 공부", "vt-study"), (f"study/{key}", S.TOPIC_NAME[key], f"vt-topic-{key}")],
                 section="study", katex=True, viewer=True, desc=n.get("summary") or n["title"])


# ── 논문 분석 ─────────────────────────────────────────────
def paper_cite(p: dict) -> str:
    return " ".join(b for b in (p.get("venue"), p.get("year")) if b)


def papers_index(papers: list) -> str:
    depth = 1
    rows = "".join(
        row(f'{p["slug"]}/', p["title"], f'vt-paper-{p["slug"]}', meta=", ".join(b for b in (paper_cite(p), p.get("field")) if b),
            desc=p.get("summary", ""))
        for p in papers)
    tb = title_block("논문 분석", "vt-papers",
                     "읽은 논문을 같은 질문으로 정리했습니다. 어떤 문제를 풀었는지, 무엇이 새로운지, 어떻게 검증했는지, "
                     "한계는 무엇인지, 제 프로젝트에는 어떻게 쓸 수 있는지.",
                     [("논문", f"{len(papers)}편")])
    body = f"""<div class="page doc">
{tb}
<ol class="contents">
  {rows}
</ol>
</div>"""
    return shell(title="논문 분석 - 오예준", path="papers/", depth=depth, body=body, trail=[], section="papers",
                 desc="오예준이 읽고 정리한 논문 분석.")


def paper_page(p: dict, prev: dict | None, nxt: dict | None) -> str:
    depth = 2
    link = p.get("link", "")
    link_html = (f'<a class="out" href="{esc(link)}" rel="noopener">원문 보기<svg class="i-out" aria-hidden="true">'
                 f'<use href="#i-out"/></svg></a>') if link else ""
    byline = [("저자", p.get("authors")), ("발표", paper_cite(p)), ("분야", p.get("field")), ("원문", link_html)]
    a = (rel(f"papers/{prev['slug']}", depth), prev["title"]) if prev else None
    b = (rel(f"papers/{nxt['slug']}", depth), nxt["title"]) if nxt else None
    pn = pn_nav(a, b, "다른 논문 분석")
    tb = title_block(p["title"], f'vt-paper-{p["slug"]}', p.get("summary", ""), byline)
    body = f"""<article class="page doc note">
{tb}
{reading(p)}
{pn}
</article>"""
    return shell(title=f'{p.get("short") or p["title"]} 논문 분석 - 오예준', path=f"papers/{p['slug']}/", depth=depth, body=body,
                 trail=[("papers", "논문 분석", "vt-papers")], section="papers", katex=True, viewer=True,
                 desc=p.get("summary") or p["title"])


# ── 예전 주소 ─────────────────────────────────────────────
REDIRECT_JS = '<script>var h=location.hash.slice(1);location.replace("/{t}"+(/^[a-z0-9-]+$/.test(h)?h+"/":""));</script>'


def redirect_page(target: str, label: str, hash_map: bool = False) -> str:
    """target: 사이트 뿌리 기준 새 경로. hash_map이면 #프로젝트 를 하위 경로로 바꿔 넘긴다."""
    js = REDIRECT_JS.replace("{t}", target) if hash_map else ""
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<title>{label}(으)로 이동 - 오예준</title>
{js}<meta http-equiv="refresh" content="0; url=/{target}">
<link rel="canonical" href="{SITE_URL}{target}">
<meta name="robots" content="noindex">
</head><body><p><a href="/{target}">{label}(으)로 이동</a></p></body></html>
"""


# ── 자산 ─────────────────────────────────────────────────
def redact_certificate(src: Path, dst: Path) -> None:
    """대상 상장 사진의 학번 칸을 종이 색으로 덮는다(1100×1416 원본 기준 좌표)."""
    im = Image.open(src).convert("RGB")
    sx, sy = im.width / 1100, im.height / 1416
    box = (int(664 * sx), int(518 * sy), int(880 * sx), int(570 * sy))
    sample = im.crop((box[2] + 6, box[1], box[2] + 40, box[3])).resize((1, 1)).getpixel((0, 0))
    ImageDraw.Draw(im).rectangle(box, fill=sample)
    im.save(dst, quality=88)


def redact_teammates(src: Path, dst: Path) -> None:
    """금상 상장 사진에서 팀원 세 명의 이름을 종이 색으로 덮는다(1697×2400 원본 기준 좌표). 본인 이름은 남긴다."""
    im = Image.open(src).convert("RGB")
    sx, sy = im.width / 1697, im.height / 2400
    box = (int(1004 * sx), int(952 * sy), int(1522 * sx), int(1018 * sy))
    sample = im.crop((box[0], box[3] + 8, box[2], box[3] + 30)).resize((1, 1)).getpixel((0, 0))
    ImageDraw.Draw(im).rectangle(box, fill=sample)
    im.save(dst, quality=88)


def portrait(dst: Path) -> None:
    with Image.open(PROFILE / "오예준 사진.png") as im:
        im = im.convert("RGB")
        im.thumbnail((720, 960))
        im.save(dst, quality=88)


def add_img_dims(html: str, out_dir: Path) -> str:
    def repl(m: re.Match) -> str:
        tag = m.group(0)
        if " width=" in tag:
            return tag
        m2 = re.search(r'src="([^"]+)"', tag)
        if not m2:
            return tag
        src = m2.group(1)
        path = (out_dir / src).resolve()
        if not path.exists():
            raise SystemExit(f"missing image {src} in {out_dir}")
        with Image.open(path) as im:
            w, h = im.size
        return tag[:-1].rstrip("/").rstrip() + f' width="{w}" height="{h}" loading="lazy" decoding="async">'
    return re.sub(r"<img\b[^>]*>", repl, html)


def subset_fonts(text: str, dst: Path) -> None:
    from fontTools import subset
    chars = set(text) | {chr(c) for c in range(0x20, 0x7F)} | set("–—→←↓≈≥≤×−ŝΔ²³°±…‘’“”")
    chars.discard("·")
    unicodes = ",".join(f"U+{ord(c):04X}" for c in sorted(chars) if ord(c) >= 0x20)
    jobs = [(PRETENDARD / "dist" / "web" / "variable" / "woff2" / "PretendardVariable.woff2", "pretendard.woff2"),
            (FONTS / "source-code-pro-400.woff2", "code-400.woff2"),
            (FONTS / "source-code-pro-600.woff2", "code-600.woff2")]
    for src, name in jobs:
        subset.main([str(src), f"--unicodes={unicodes}", "--flavor=woff2", f"--output-file={dst / name}",
                     "--layout-features=*", "--no-hinting"])
    lic = PRETENDARD / "LICENSE"
    if lic.exists():
        shutil.copy(lic, dst / "LICENSE-Pretendard-OFL.txt")
    for lic in FONTS.glob("LICENSE-SourceCodePro*"):
        shutil.copy(lic, dst / lic.name)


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
    shutil.copy(SRC / "site.js", OUT / "assets" / "site.js")
    (OUT / "assets" / "favicon.svg").write_text(FAVICON, encoding="utf-8")

    notes = S.load_study()
    papers = S.load_papers()
    S.render([n for v in notes.values() for n in v], "../")
    S.render(papers, "../")
    S.copy_katex(OUT / "assets")
    n_img = sum(S.export_images(k, OUT / "study" / k / "img") for k in notes)
    if (S.PAPERS / "img").exists():
        n_img += S.export_images("../papers", OUT / "papers" / "img")

    pages = {OUT: home_page(notes, papers), OUT / "about": about_page(), OUT / "projects": projects_index()}
    for key in SECTOR_ORDER:
        pages[OUT / "projects" / key] = sector_page(key)
        for i, e in enumerate(ENTRIES[key]):
            pages[OUT / "projects" / key / e["id"]] = project_page(key, i)
    # 지원처별 사본: projects/<slug>/ 와 그 아래 프로젝트 페이지 (사이트에 링크하지 않는 주소)
    for slug, v in VARIANTS.items():
        ves = variant_entries(v)
        pages[OUT / "projects" / slug] = sector_page(v["sector"], ves, f"projects/{slug}/", v.get("highlight", True), v.get("sector_over"))
        for i, e in enumerate(ves):
            pages[OUT / "projects" / slug / e["id"]] = project_page(v["sector"], i, ves, f"projects/{slug}")
    # 에드워드코리아 제품Test 지원 사본: 첫 화면, 직무 연결표, 대표 프로젝트 4개 (사이트에 링크하지 않는 주소)
    pages[OUT / "projects" / E.SLUG] = edwards_home()
    for i, p in enumerate(E.PROJECTS):
        pages[OUT / "projects" / E.SLUG / p["id"]] = edwards_project(i)
    pages[OUT / "study"] = study_index(notes)
    for key, ns in notes.items():
        pages[OUT / "study" / key] = topic_page(key, ns)
        for i, n in enumerate(ns):
            pages[OUT / "study" / key / n["slug"]] = note_page(n, ns[i - 1] if i else None, ns[i + 1] if i + 1 < len(ns) else None)
    pages[OUT / "papers"] = papers_index(papers)
    for i, p in enumerate(papers):
        pages[OUT / "papers" / p["slug"]] = paper_page(p, papers[i - 1] if i else None, papers[i + 1] if i + 1 < len(papers) else None)

    used = set()
    for html in pages.values():
        used |= set(re.findall(r'photos/([\w\-.]+)', html))
    for name in sorted(used):
        if name == "p7-award-advantech.jpg":
            redact_certificate(PHOTOS / name, OUT / "photos" / name)
        elif name == "p7-award-aerotech.jpg":
            redact_teammates(PHOTOS / name, OUT / "photos" / name)
        elif name == "oh-yejun.jpg":
            portrait(OUT / "photos" / name)
        else:
            shutil.copy(PHOTOS / name, OUT / "photos" / name)

    all_text = ""
    for out_dir, html in pages.items():
        out_dir.mkdir(parents=True, exist_ok=True)
        html = add_img_dims(html, out_dir)
        posix = out_dir.as_posix() + "/"
        if "/study/" not in posix and "/papers/" not in posix:
            leftover = re.findall(r"\{(?:F|T|root|dg:[\w-]+|id)\}", html)
            if leftover:
                raise SystemExit(f"unfilled tokens in {out_dir}: {set(leftover)}")
        (out_dir / "index.html").write_text(html, encoding="utf-8")
        all_text += html

    # 예전 주소
    redirects = {}
    for key in SECTOR_ORDER:
        redirects[OUT / key] = redirect_page(f"projects/{key}/", SECTORS[key]["name"], hash_map=True)
    redirects[OUT / "driving"] = redirect_page("projects/robotics/", "로보틱스/자율주행", hash_map=True)
    redirects[OUT / "knowledge"] = redirect_page("study/", "기술 공부")
    paper_slugs = {p["slug"] for p in papers}
    for folder, slugs in OLD_KNOWLEDGE.items():
        if folder == "papers":
            redirects[OUT / "knowledge" / folder] = redirect_page("papers/", "논문 분석")
            for slug in slugs:
                redirects[OUT / "knowledge" / folder / slug] = redirect_page(
                    f"papers/{slug}/" if slug in paper_slugs else "papers/", "논문 분석")
            continue
        topic_slugs = {n["slug"] for n in notes.get(folder, [])}
        base = f"study/{folder}/" if topic_slugs else "study/"
        redirects[OUT / "knowledge" / folder] = redirect_page(base, "기술 공부")
        for slug in slugs:
            redirects[OUT / "knowledge" / folder / slug] = redirect_page(
                f"study/{folder}/{slug}/" if slug in topic_slugs else base, "기술 공부")
    # 잠깐 공개했던 정렬 사본 주소
    redirects[OUT / "projects" / "robotics-vacatio"] = redirect_page("projects/vacatio/", "로보틱스/자율주행")
    for out_dir, html in redirects.items():
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(html, encoding="utf-8")

    subset_fonts(all_text, OUT / "assets" / "fonts")
    dots = [str(p.relative_to(OUT)) for p, h in pages.items() if "·" in h]
    if dots:
        print("WARNING middle dot in:", dots[:10])
    total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"built {len(pages)} pages, {len(redirects)} redirects, {len(used)} photos, {n_img} note images, "
          f"{sum(len(v) for v in notes.values())} notes, {len(papers)} papers, {total / 1024 / 1024:.1f} MB -> {OUT}")


if __name__ == "__main__":
    main()
