"""기술 공부 노트와 논문 분석 읽기.

src/study/<주제>/<노트>.md   머리말(title, summary, kind, source, project_id, group, order, keywords) + 본문
src/study/<주제>/img/*.png   노트 그림 → 빌드 때 WebP로 바꿔 docs/study/<주제>/img/ 에 넣는다
src/papers/<논문>.md        머리말(title, short, authors, venue, year, field, link, summary, order) + 본문

수식($...$, $$...$$)은 빌드 때 KaTeX(tools/node_modules)로 HTML을 만든다. 게시본은 외부 요청이 없다.
코드 블록은 Pygments로 단색 강조만 붙인다.
"""
from __future__ import annotations

import html as H
import json
import re
import shutil
import subprocess
from pathlib import Path

import markdown
from PIL import Image

HERE = Path(__file__).resolve().parent
STUDY = HERE / "src" / "study"
PAPERS = HERE / "src" / "papers"
TOOLS = HERE / "tools"

# 주제 순서, 이름, 목록 화면 설명. 폴더 이름이 slug와 같아야 한다.
TOPICS = [
    ("slam", "SLAM과 위치 추정", "로봇이 움직이면서 자기 위치를 추정하는 방법. 운동 모델과 센서 모델에서 VIO, 장소 인식, OpenVINS 코드까지."),
    ("tracking", "LiDAR 인지와 추적", "점군에서 물체를 찾고 프레임마다 같은 물체를 이어 붙이는 과정. 자율주행 동아리에서 쓴 알고리즘."),
    ("vision", "비전과 센서 보정", "특징점 추적, 이상치 제거, 카메라와 LiDAR 보정."),
    ("control", "제어와 상태 추정", "칼만 필터, 쿼터니언, 단일 루프와 이중 루프 PID."),
    ("planning", "경로 계획", "RRT와 RRT*의 원리와 코드, 드론 적용, 불확실성 아래의 계획."),
    ("ros", "ROS 2와 PX4", "ROS 2의 노드와 통신, 실행 환경, PX4 Offboard 제어."),
    ("basics", "딥러닝과 Python", "신경망 학습의 기본 원리와 Python 기초."),
]
TOPIC_NAME = {k: n for k, n, _ in TOPICS}
TOPIC_DESC = {k: d for k, _, d in TOPICS}


def parse(path: Path) -> dict:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise SystemExit(f"front matter missing: {path}")
    meta: dict = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    meta["body"] = text[m.end():].replace("\\~", "~")
    meta["slug"] = path.stem
    try:
        meta["order"] = int(meta.get("order") or 50)
    except ValueError:
        meta["order"] = 50
    for k in ("group", "summary", "kind", "source", "project_id", "keywords"):
        meta.setdefault(k, "")
    meta["src_path"] = path
    return meta


def load_study() -> dict[str, list[dict]]:
    notes: dict[str, list[dict]] = {k: [] for k, _, _ in TOPICS}
    if STUDY.exists():
        for f in sorted(STUDY.glob("*/*.md")):
            topic = f.parent.name
            if topic not in notes:
                raise SystemExit(f"unknown topic {topic} for {f}")
            n = parse(f)
            n["topic"] = topic
            notes[topic].append(n)
    for v in notes.values():
        v.sort(key=lambda n: (n["order"], n["title"]))
    return {k: v for k, v in notes.items() if v}


def load_papers() -> list[dict]:
    if not PAPERS.exists():
        return []
    papers = [parse(f) for f in sorted(PAPERS.glob("*.md"))]
    papers.sort(key=lambda p: (p["order"], p["title"]))
    return papers


# ── 마크다운 + 수식 ───────────────────────────────────────
# 인라인 수식 앞뒤 검사는 ASCII 영숫자만 본다. 한글 조사가 바로 붙는 "$h$를" 같은 경우도 수식으로 잡기 위해서다.
MATH_RE = re.compile(r"\$\$(.+?)\$\$|(?<![\\$A-Za-z0-9])\$(?!\s)([^$\n]+?)(?<!\s)\$(?![A-Za-z0-9$])", re.S)
CODE_RE = re.compile(r"(^[ \t]*```.*?^[ \t]*```[ \t]*$|`[^`\n]+`)", re.S | re.M)


def extract_math(md: str, store: list) -> str:
    out = []
    for i, part in enumerate(CODE_RE.split(md)):
        if i % 2 == 1:
            out.append(part)
            continue

        def sub(m):
            tex, display = (m.group(1), True) if m.group(1) is not None else (m.group(2), False)
            store.append((tex.strip(), display))
            key = f"KXMATH{len(store) - 1}X"
            return f"\n\n{key}\n\n" if display else key
        out.append(MATH_RE.sub(sub, part))
    return "".join(out)


def render_math(items: list) -> list:
    if not items:
        return []
    r = subprocess.run(["node", str(TOOLS / "katex-render.cjs")], input=json.dumps(items),
                       capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(r.stdout)


def slugify(value: str, sep: str) -> str:
    v = re.sub(r"[^\w\s-]", "", value, flags=re.U).strip().lower()
    return re.sub(r"[\s_]+", sep, v) or "s"


IMG_P = re.compile(r'<p>\s*(<img [^>]+>)\s*</p>')
IMG = re.compile(r'<img ([^>]+?)\s*/?>')


def attr(tag: str, name: str) -> str:
    m = re.search(rf'{name}="([^"]*)"', tag)
    return m.group(1) if m else ""


def to_html(md: str, math_html: list, img_base: str) -> tuple[str, list]:
    """img_base: 노트 페이지에서 그림 폴더까지의 상대 경로(예: '../')."""
    conv = markdown.Markdown(
        extensions=["tables", "fenced_code", "sane_lists", "toc", "codehilite"],
        extension_configs={"toc": {"slugify": slugify, "toc_depth": "2-2"},
                           "codehilite": {"css_class": "code", "guess_lang": False, "use_pygments": True}})
    out = conv.convert(md)
    toc = [(t["id"], t["name"]) for t in conv.toc_tokens]

    def put(m):
        h = math_html[int(m.group(1))]
        return h if h else H.escape(m.group(0))
    out = re.sub(r"<p>KXMATH(\d+)X</p>", lambda m: f'<div class="math">{put(m)}</div>', out)
    out = re.sub(r"KXMATH(\d+)X", put, out)

    count = [0]

    def figure(m):
        tag = m.group(1)
        src, alt, cap = attr(tag, "src"), attr(tag, "alt"), attr(tag, "title")
        count[0] += 1
        webp = img_base + re.sub(r"\.(png|jpe?g)$", ".webp", src, flags=re.I)
        caption = cap or alt
        return (f'<figure class="fig"><a class="zoom" href="{webp}"><img src="{webp}" alt="{alt}"></a>'
                f'<figcaption><span class="fig-n">그림 {count[0]}</span>{caption}</figcaption></figure>')
    out = IMG_P.sub(figure, out)
    out = out.replace("<table>", '<div class="tbl"><table>').replace("</table>", "</table></div>")
    return out, toc


def render(docs: list[dict], img_base: str) -> None:
    """모든 문서의 수식을 한 번에 KaTeX로 그리고 d['html'], d['toc']를 채운다."""
    store: list = []
    pending = []
    for d in docs:
        pending.append((d, extract_math(d["body"], store)))
    rendered = render_math(store)
    for d, md in pending:
        d["html"], d["toc"] = to_html(md, rendered, img_base)


def export_images(topic: str, dst: Path) -> int:
    """src/study/<주제>/img/*.png → dst/*.webp (긴 변 1600px 이하)."""
    src = STUDY / topic / "img"
    if not src.exists():
        return 0
    dst.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in sorted(src.iterdir()):
        if f.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
            continue
        with Image.open(f) as im:
            im = im.convert("RGB")
            if max(im.size) > 1600:
                im.thumbnail((1600, 1600))
            im.save(dst / (f.stem + ".webp"), "WEBP", quality=86, method=6)
        n += 1
    return n


def copy_katex(out_assets: Path) -> None:
    src = TOOLS / "node_modules" / "katex" / "dist"
    dst = out_assets / "katex"
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copy(src / "katex.min.css", dst / "katex.min.css")
    (dst / "fonts").mkdir(exist_ok=True)
    for f in (src / "fonts").glob("*.woff2"):
        shutil.copy(f, dst / "fonts" / f.name)
    lic = TOOLS / "node_modules" / "katex" / "LICENSE"
    if lic.exists():
        shutil.copy(lic, dst / "LICENSE.txt")
