"""오예준 포트폴리오 웹판 빌드.

src/chapters/*.html(장 원본) + src/site.css → docs/ (GitHub Pages가 내보내는 폴더)
  docs/index.html            전체
  docs/robotics/index.html   로보틱스
  docs/driving/index.html    자율주행
  docs/ai/index.html         AI

실행:  python build.py
사진은 상위 폴더의 photos/ 에서, 폰트는 assets/fonts/ 에서 가져온다.
장 원본의 {n}=장 번호, {link}=정리 띠 문장, {root}=상대 경로 앞부분.
"""
from __future__ import annotations

import re
import shutil
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PROFILE = HERE.parent
SRC = HERE / "src"
OUT = HERE / "docs"
PHOTOS = PROFILE / "photos"
FONTS = PROFILE / "assets" / "fonts"

SITE_URL = "https://ohyejun1805.github.io/"
EMAIL = "yjun1805@naver.com"
GITHUB = "https://github.com/ohyejun1805"

# ── 장 정보 ───────────────────────────────────────────────
CHAPTERS = {
    "couv": ("Co-UV 화재 순찰 로봇", "ROS 2 통합 · 멀티모달 위험도 모델 · Jetson 추론"),
    "roverx": ("ROVER-X 슬립 예측", "필드 데이터 · 자동 라벨 · 학습 · 기준선 평가"),
    "campus": ("캠퍼스 자율 배송 로봇", "주행 가능 영역 분할 미세조정 · Costmap 융합"),
    "alm": ("ALM 4륜 독립조향", "자율주행 팀장 · FAST-LIO2 · ROS 2–MCU 통신"),
    "uavugv": ("UAV–UGV 3D 지도 정합", "RTAB-Map · FFT 전역 탐색 · ICP"),
    "gigacha": ("기가차 자율주행 동아리", "MORAI 인지 모델 실패 원인 분석 · 실차 디버깅"),
    "lab": ("학부연구생 · 영상 인식", "지형 분할 오분류 분석 · PX4 · OpenVINS"),
    "vla": ("VLA 로봇 연구동향 분석", "SciVal 488편 · 모방학습·World Model 흐름"),
}

LINK_DEFAULT = {
    "couv": "ROS 2 로봇의 센서·주행·관제를 통합하고, 시뮬레이션 검증부터 학습 모델의 실차 추론 시험까지 이어 본 경험.",
    "roverx": "실주행 데이터를 수집·라벨링해 학습하고, 기준선 비교로 실패 원인을 짚어 다음 실험을 정한 경험.",
    "campus": "실주행 로그로 데이터셋을 만들어 모델을 미세조정하고, 그 출력을 로봇의 경로계획 입력으로 연결한 경험.",
    "alm": "상위 ROS 2 명령부터 MCU 제어까지 통신 규격을 맞추고, 오류 구간을 단계별로 분리해 확인한 제어·통신 통합 경험.",
    "uavugv": "서로 다른 로봇의 센서 데이터를 하나의 좌표계로 묶어, 실제 환경을 공통 공간 표현으로 만든 경험.",
    "gigacha": "시뮬레이션 평가에서 실패 원인을 데이터 분포로 찾아 보강하고, 독립된 평가 데이터로 개선을 확인한 경험.",
    "lab": "성능 저하의 원인을 모델 구조가 아니라 원본 영상과 라벨 정의에서 찾아 고친 경험.",
    "vla": "모방학습·VLA·로봇 데이터셋의 흐름을 데이터로 정리했고, 시뮬레이션과 실제 로봇 사이의 간극이 핵심 과제임을 확인한 분석.",
}
LINK_FIELD = {
    ("couv", "ai"): "RGB·열화상·CO 세 입력을 하나의 위험도로 묶는 모델을 학습하고, TensorRT로 변환해 Jetson에서 실시간 추론까지 확인한 경험.",
    ("roverx", "ai"): "시간 정렬과 시각 오도메트리로 학습 라벨을 자동으로 만들고, 주행 단위 분할과 기준선 비교로 모델을 평가한 경험.",
    ("alm", "driving"): "3D LiDAR 지도에서 Nav2 경로계획, MCU 제어 명령까지 자율주행 소프트웨어 흐름을 이어 붙인 경험.",
    ("lab", "driving"): "카메라 지형 분할을 주행 비용으로 연결하는 연구에서, 성능 저하의 원인을 라벨 정의에서 찾아 고친 경험.",
}

# ── 페이지 정의 ───────────────────────────────────────────
PAGES = {
    "all": {
        "dir": "", "nav": "전체", "field": "로보틱스 · 자율주행 · AI",
        "title": "오예준 기술 포트폴리오",
        "desc": "인하대학교 전기전자공학과 오예준의 로보틱스·자율주행·AI 프로젝트 포트폴리오.",
        "thesis": "실제 로봇에서 데이터를 모으고,<br>실험으로 기능을 개선합니다.",
        "order": ["couv", "roverx", "campus", "alm", "uavugv", "gigacha", "lab", "vla"],
        "stack": [("로봇", "ROS 2 · Nav2 · TurtleBot3"), ("지도·측위", "FAST-LIO2 · RTAB-Map · ICP"),
                  ("학습·배포", "PyTorch · ONNX · TensorRT"), ("시뮬레이션", "Gazebo · MORAI"),
                  ("센서", "RGB-D · 열화상 · LiDAR · IMU"), ("개발 환경", "Ubuntu · Jetson · Python · C++")],
    },
    "robotics": {
        "dir": "robotics", "nav": "로보틱스", "field": "로보틱스",
        "title": "오예준 · 로보틱스 포트폴리오",
        "desc": "ROS 2 로봇 통합, LiDAR·RGB-D 지도와 정합, 장치 통신 경험을 모은 로보틱스 포트폴리오.",
        "thesis": "센서와 제어기를 ROS 2로 묶어<br>실제 로봇을 움직이고 확인합니다.",
        "order": ["couv", "alm", "uavugv", "roverx"],
        "stack": [("로봇", "ROS 2 Humble · Nav2 · TurtleBot3"), ("지도·측위", "FAST-LIO2 · RTAB-Map · ICP · ESKF"),
                  ("센서", "Livox MID-360 · RGB-D · 열화상 · IMU"), ("장치", "Jetson Orin Nano · STM32(UART)"),
                  ("시뮬레이션", "Gazebo"), ("언어", "Python · C++")],
        "tasks": [
            ("SLAM·3D 지도", "FAST-LIO2 3D 지도를 2D 격자로 투영해 Nav2 연결, RTAB-Map 지도 두 장 정합", ["alm", "uavugv"]),
            ("자율 순찰", "TurtleBot3 기반 SLAM·Nav2 순찰, waypoint 9곳 순찰 후 복귀", ["couv"]),
            ("장치 통신", "ROS 2 상위 명령을 MCU 펌웨어 규격과 대조해 UART 규격 수정", ["alm"]),
            ("센서 정합", "Depth로 RGB를 열화상에 투영, RGB-D·바퀴 로그 시간 정렬", ["couv", "roverx"]),
            ("시뮬레이션 → 실기", "Gazebo 시나리오 검증 뒤 실차 시험", ["couv", "roverx"]),
            ("원인 분석", "센서 입력 → 좌표계 → 주행 명령 단계별 점검, 기준선 비교", ["alm", "roverx"]),
        ],
    },
    "driving": {
        "dir": "driving", "nav": "자율주행", "field": "자율주행",
        "title": "오예준 · 자율주행 포트폴리오",
        "desc": "주행 가능 영역 인지, 장애물 검출 개선, LiDAR 지도와 경로계획 연결 경험을 모은 자율주행 포트폴리오.",
        "thesis": "주행 데이터로 인지 모델을 만들고,<br>경로계획 입력까지 연결합니다.",
        "order": ["campus", "gigacha", "alm", "lab"],
        "stack": [("인지", "YOLOv8n-seg · PIDNet-S"), ("지도·경로", "FAST-LIO2 · Nav2 · Costmap"),
                  ("센서", "RealSense D455 · Livox MID-360"), ("시뮬레이션", "MORAI"),
                  ("배포", "ONNX · TensorRT · Jetson"), ("언어", "Python · C++")],
        "tasks": [
            ("주행 가능 영역", "캠퍼스 rosbag으로 Free Path 데이터셋 구축, YOLOv8n-seg 미세조정", ["campus"]),
            ("장애물 검출", "MORAI 미검출 원인을 데이터 분포에서 찾아 보강, 재현율 58.2% → 75.9%", ["gigacha"]),
            ("Costmap", "분할 결과를 격자 비용에 융합해 지역 경로계획 입력으로 연결", ["campus"]),
            ("지도·경로계획", "FAST-LIO2 3D 지도 → 2D 격자 → Nav2 Hybrid-A*·MPPI", ["alm"]),
            ("실차", "HL만도 1/5 스케일카 EKF 검토, 조향 중앙값 조정 참여", ["gigacha"]),
            ("지형 인식", "지형 분할 오분류 원인을 라벨 정의에서 찾아 수정", ["lab"]),
        ],
    },
    "ai": {
        "dir": "ai", "nav": "AI", "field": "AI · 머신러닝",
        "title": "오예준 · AI 포트폴리오",
        "desc": "로봇 데이터로 데이터셋을 만들고 학습·평가·엣지 배포까지 한 경험을 모은 AI 포트폴리오.",
        "thesis": "로봇이 모은 데이터로 학습하고,<br>실패 원인을 데이터에서 찾습니다.",
        "order": ["couv", "roverx", "campus", "gigacha", "lab", "vla"],
        "stack": [("학습", "PyTorch"), ("모델", "ResNet18 · YOLOv8n-seg · PIDNet-S · MobileNetV3 · GRU"),
                  ("배포", "ONNX · TensorRT · Jetson"), ("데이터", "rosbag · 센서 시계열 정렬 · 증강"),
                  ("분석", "SciVal"), ("언어", "Python · C++")],
        "tasks": [
            ("데이터셋 구축", "rosbag 정제·증강으로 476장, 시각 오도메트리로 슬립 라벨 7,342개 자동 생성", ["campus", "roverx"]),
            ("시계열 처리", "바퀴–카메라 지연 −40~−60 ms 정렬, 10프레임 GRU·CO 10초 이력 입력", ["roverx", "couv"]),
            ("학습·평가", "주행·bag 단위 분할, 3개 시드 평균, 상수 예측 기준선 비교", ["roverx", "gigacha"]),
            ("엣지 배포", "TensorRT 변환, Jetson 추론 중앙값 33 ms, FP16 3.4배 가속", ["couv", "campus"]),
            ("실패 원인 분석", "미검출·오분류 원인을 데이터 분포와 라벨 정의에서 추적", ["gigacha", "lab"]),
            ("리서치", "VLA 로봇 연구 488편 동향 분석 포스터 단독 작성", ["vla"]),
        ],
    },
}
NAV_ORDER = ["all", "robotics", "driving", "ai"]

AWARDS = """
<li><b>대상</b><span>2026 Advantech AIoT Innoworks<small>Co-UV 순찰 로봇 · 인하대학교 총장상 · 2026.12.17</small></span></li>
<li><b>금상</b><span>에어로텍 트랙 경진대회<small>Co-UV 화재 순찰 로봇 · 팀 성과 · 2026.10</small></span></li>
<li><b>장려상</b><span>2026-2 연구동향분석 포스터 경진대회<small>VLA 로봇 연구 분석 · 단독</small></span></li>
<li><b>수행</b><span>한이음 드림업(ICT멘토링)<small>캠퍼스 자율 배송 로봇 · 2026.04–10</small></span></li>
<li><b>참가</b><span>2026 대학생 AI·SW 모빌리티 경진대회<small>KATRI · THE GIGACHA · 2026.10.30–31</small></span></li>
"""

SPRITE = """<svg width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute">
  <defs><g id="st-n"><circle r="1.85" fill="#FFFFFF"/><circle r="1.2" fill="#FFFFFF" stroke="#1B2F55" stroke-width="0.6"/></g></defs>
</svg>"""


def rel_root(page: dict) -> str:
    return "../" if page["dir"] else ""


def page_href(key: str, from_page: dict) -> str:
    target = PAGES[key]["dir"]
    root = rel_root(from_page)
    return f"{root}{target + '/' if target else ''}" or "./"


def nav_html(current: str) -> str:
    me = PAGES[current]
    items = []
    for key in NAV_ORDER:
        cur = ' aria-current="page"' if key == current else ""
        items.append(f'<li><a href="{page_href(key, me)}"{cur}>{PAGES[key]["nav"]}</a></li>')
    return "\n        ".join(items)


def chapter_html(cid: str, n: int, page_key: str, root: str) -> str:
    raw = (SRC / "chapters" / f"{cid}.html").read_text(encoding="utf-8")
    link = LINK_FIELD.get((cid, page_key), LINK_DEFAULT[cid])
    return raw.replace("{n}", str(n)).replace("{link}", escape(link, quote=False)).replace("{root}", root)


def hero_right(page_key: str, page: dict, numbers: dict[str, int]) -> str:
    if page_key == "all":
        rows = []
        for i, key in enumerate(["robotics", "driving", "ai"], 1):
            p = PAGES[key]
            names = " · ".join(CHAPTERS[c][0] for c in p["order"])
            rows.append(
                f'<li><a href="{page_href(key, page)}"><span class="no">{i}</span>'
                f'<span class="t">{p["nav"]}<small>{names}</small></span><span class="go" aria-hidden="true">→</span></a></li>')
        toc = "\n            ".join(rows)
        first = f"""<section>
          <h2 class="sh h-row">분야별로 보기 <span>프로젝트</span></h2>
          <ol class="toc">
            {toc}
          </ol>
        </section>"""
    else:
        rows = []
        for task, did, refs in page["tasks"]:
            links = " · ".join(f'<a href="#{r}">{numbers[r]}</a>' for r in refs)
            rows.append(f'<tr><td class="k">{task}</td><td>{did}</td><td class="n">{links}</td></tr>')
        body = "\n              ".join(rows)
        first = f"""<section>
          <p class="cap"><span class="no">표 0.1</span>이 분야에서 해 본 일</p>
          <table>
            <thead><tr><th>분야</th><th>해 본 일</th><th class="n">장</th></tr></thead>
            <tbody>
              {body}
            </tbody>
          </table>
        </section>"""
    return first


def toc_html(page: dict, numbers: dict[str, int]) -> str:
    rows = []
    for cid in page["order"]:
        name, sub = CHAPTERS[cid]
        rows.append(f'<li><a href="#{cid}"><span class="no">{numbers[cid]}</span>'
                    f'<span class="t">{name}<small>{sub}</small></span><span class="go" aria-hidden="true">↓</span></a></li>')
    return "\n            ".join(rows)


def build_page(key: str) -> str:
    page = PAGES[key]
    root = rel_root(page)
    numbers = {cid: i for i, cid in enumerate(page["order"], 1)}
    chapters = "\n\n".join(chapter_html(cid, numbers[cid], key, root) for cid in page["order"])
    stack = "\n            ".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in page["stack"])
    canonical = SITE_URL + (page["dir"] + "/" if page["dir"] else "")
    thesis_plain = page["thesis"].replace("<br>", " ")
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{page["title"]}</title>
<meta name="description" content="{page["desc"]}">
<meta name="author" content="오예준">
<meta name="theme-color" content="#1B2F55">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{page["title"]}">
<meta property="og:description" content="{thesis_plain}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE_URL}photos/r1-couv-robot.jpg">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{root}assets/fonts/NotoSansKR-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/site.css">
</head>
<body>
<a class="skip" href="#main">본문 바로가기</a>
{SPRITE}

<header class="bar">
  <div class="wrap">
    <a class="brand" href="{page_href('all', page)}"><b>오예준</b><span>기술 포트폴리오</span></a>
    <nav aria-label="분야">
      <ul class="nav">
        {nav_html(key)}
      </ul>
    </nav>
  </div>
</header>

<main id="main">
<section class="hero" aria-labelledby="thesis">
  <div class="wrap">
    <div class="hero-h">
      <div class="cl" aria-hidden="true">0</div>
      <h1 id="thesis">{page["thesis"]}</h1>
    </div>
    <div class="hero-b">
      <div>
        <dl class="who">
          <dt>성명</dt><dd class="name">오예준</dd>
          <dt>소속</dt><dd>인하대학교 전기전자공학과 3학년 2학기 · 미래자동차공학 부전공</dd>
          <dt>분야</dt><dd>{page["field"]}</dd>
          <dt>이메일</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd>
          <dt>GitHub</dt><dd><a href="{GITHUB}">github.com/ohyejun1805</a></dd>
        </dl>
        {hero_right(key, page, numbers)}
      </div>
      <div>
        <section>
          <h2 class="sh h-row">목차 <span>장</span></h2>
          <ol class="toc">
            {toc_html(page, numbers)}
          </ol>
        </section>
        <section>
          <h2 class="sh">기술 기반</h2>
          <dl class="stack">
            {stack}
          </dl>
        </section>
      </div>
    </div>
  </div>
</section>

{chapters}

<section class="end" aria-labelledby="end-t">
  <div class="wrap">
    <header class="ch-h">
      <div class="cl" aria-hidden="true">{len(page["order"]) + 1}</div>
      <div class="ttl"><h2 id="end-t">수상과 활동</h2></div>
    </header>
    <div class="end-b">
      <div class="awards2">
        <figure>
          <div class="ph paper" style="--ar: 1100 / 1416;"><img src="{root}photos/p7-award-advantech.jpg" alt="2026 Advantech Innoworks Project 대상 상장. 팀명 Co-UV, 인하대학교 총장 명의."></div>
          <figcaption><b>대상</b>2026 Advantech AIoT Innoworks · 인하대학교 총장상</figcaption>
        </figure>
        <ul class="awards">
          {AWARDS.strip()}
        </ul>
      </div>
      <div class="colophon">
        <p class="c-thesis">{page["thesis"]}</p>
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


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" fill="#1B2F55"/><text x="16" y="23" text-anchor="middle" font-family="Malgun Gothic, sans-serif" font-weight="800" font-size="19" fill="#fff">오</text></svg>"""


def redact_certificate(src: Path, dst: Path) -> None:
    """상장 사진의 학번 칸을 종이 색으로 덮는다(1100×1416 원본 기준 좌표)."""
    im = Image.open(src).convert("RGB")
    sx, sy = im.width / 1100, im.height / 1416
    box = (int(664 * sx), int(522 * sy), int(820 * sx), int(566 * sy))
    # 덮을 색: 상자 바로 오른쪽 종이 영역의 평균
    sample = im.crop((box[2] + 10, box[1], box[2] + 50, box[3])).resize((1, 1)).getpixel((0, 0))
    ImageDraw.Draw(im).rectangle(box, fill=sample)
    im.save(dst, quality=88)


def add_img_dims(html: str, out_dir: Path) -> str:
    def repl(m: re.Match) -> str:
        tag = m.group(0)
        src = re.search(r'src="([^"]+)"', tag).group(1)
        path = (out_dir / src).resolve()
        with Image.open(path) as im:
            w, h = im.size
        extra = f' width="{w}" height="{h}" loading="lazy" decoding="async"'
        return tag[:-1] + extra + ">"
    return re.sub(r"<img\b[^>]*>", repl, html)


def subset_fonts(text: str, dst: Path) -> None:
    from fontTools import subset
    chars = set(text) | set("0123456789.,·–—-→↓%×()/:+ ")
    chars |= {chr(c) for c in range(0x20, 0x7F)}
    unicodes = ",".join(f"U+{ord(c):04X}" for c in sorted(chars) if ord(c) >= 0x20)
    used = set(re.findall(r'url\("fonts/([^"]+)"\)', (SRC / "site.css").read_text(encoding="utf-8")))
    for name in sorted(used):
        args = [str(FONTS / name), f"--unicodes={unicodes}", "--flavor=woff2",
                f"--output-file={dst / name}", "--layout-features=*", "--no-hinting"]
        subset.main(args)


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

    pages = {key: build_page(key) for key in NAV_ORDER}

    used_photos = set()
    for html in pages.values():
        used_photos |= set(re.findall(r'photos/([\w\-.]+)', html))
    for name in sorted(used_photos):
        if name == "p7-award-advantech.jpg":
            redact_certificate(PHOTOS / name, OUT / "photos" / name)
        else:
            shutil.copy(PHOTOS / name, OUT / "photos" / name)

    all_text = ""
    for key, html in pages.items():
        out_dir = OUT / PAGES[key]["dir"] if PAGES[key]["dir"] else OUT
        out_dir.mkdir(parents=True, exist_ok=True)
        html = add_img_dims(html, out_dir)
        (out_dir / "index.html").write_text(html, encoding="utf-8")
        all_text += html
    subset_fonts(all_text, OUT / "assets" / "fonts")
    for lic in FONTS.glob("LICENSE-*"):
        shutil.copy(lic, OUT / "assets" / "fonts" / lic.name)

    total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"built {len(pages)} pages, {len(used_photos)} photos, {total / 1024 / 1024:.1f} MB → {OUT}")


if __name__ == "__main__":
    main()
