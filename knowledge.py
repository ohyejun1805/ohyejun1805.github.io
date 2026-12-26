"""기술 지식 폴더 빌드.

src/knowledge/<폴더>/<노트>.md (머리말 + 마크다운 + $수식$) → docs/knowledge/...
  docs/knowledge/index.html                 분류 폴더 목록
  docs/knowledge/<폴더>/index.html          폴더 안 노트 목록
  docs/knowledge/<폴더>/<노트>/index.html   노트 본문

수식은 빌드 때 KaTeX(tools/node_modules)로 HTML을 만들어 넣는다. 게시본은 외부 요청이 없다.
"""
from __future__ import annotations

import html as H
import json
import re
import shutil
import subprocess
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
KDIR = HERE / "src" / "knowledge"
TOOLS = HERE / "tools"

# 폴더 순서와 설명. 노트의 folder 값이 이 slug와 맞아야 한다.
FOLDERS = [
    ("slam", "SLAM, 측위", "위치 추정 모델, VIO, 장소 인식, OpenVINS 코드 읽기"),
    ("tracking", "자율주행 LiDAR 인지, 추적", "점군 군집화부터 객체 추적까지, 동아리에서 쓴 알고리즘"),
    ("vision", "비전, 센서 보정", "특징점 추적, 이상치 제거, 카메라와 LiDAR 보정"),
    ("control", "제어, 상태 추정", "칼만 필터, 쿼터니언, PID"),
    ("planning", "경로 계획", "RRT, RRT*, KD-tree와 드론 적용"),
    ("ros", "ROS 2, PX4", "ROS 2 기초, PX4 uORB, Offboard 제어"),
    ("papers", "논문, 연구", "논문 리뷰와 연구 배경 조사"),
    ("basics", "딥러닝, 프로그래밍", "딥러닝 학습 노트와 Python 기초"),
]


def parse(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise SystemExit(f"front matter missing: {path}")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    meta["body"] = text[m.end():].replace("\\~", "~")
    meta["slug"] = path.stem
    meta["order"] = int(meta.get("order", 50))
    meta.setdefault("group", "")
    return meta


def load() -> dict[str, list[dict]]:
    notes = {slug: [] for slug, _, _ in FOLDERS}
    for f in sorted(KDIR.glob("*/*.md")):
        n = parse(f)
        folder = f.parent.name
        if folder not in notes:
            raise SystemExit(f"unknown folder {folder} for {f}")
        n["folder"] = folder
        notes[folder].append(n)
    for v in notes.values():
        v.sort(key=lambda n: (n["order"], n["title"]))
    return {k: v for k, v in notes.items() if v}


# ── 마크다운 + 수식 ───────────────────────────────────────
MATH_RE = re.compile(r"\$\$(.+?)\$\$|(?<![\\$\w])\$(?!\s)([^$\n]+?)(?<!\s)\$(?![\w$])", re.S)
CODE_RE = re.compile(r"(^```.*?^```[ \t]*$|`[^`\n]+`)", re.S | re.M)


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


def to_html(md: str, math_html: list, base: int) -> tuple[str, list]:
    conv = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc"],
                             extension_configs={"toc": {"slugify": slugify, "toc_depth": "2-3"}})
    out = conv.convert(md)
    toc = [(t["id"], t["name"]) for t in conv.toc_tokens]

    def put(m):
        h = math_html[int(m.group(1)) - base]
        return h if h else H.escape(m.group(0))
    out = re.sub(r"<p>KXMATH(\d+)X</p>", put, out)
    out = re.sub(r"KXMATH(\d+)X", put, out)
    out = re.sub(r"<p>\[이미지: ?(.*?)\]</p>", r'<p class="img-note">그림: \1 (노션 원본에만 있음)</p>', out)
    out = re.sub(r"\[이미지: ?([^\]]*)\]\s*", r'<span class="img-note">그림: \1 (노션 원본에만 있음)</span>', out)
    out = out.replace("<table>", '<div class="tbl"><table>').replace("</table>", "</table></div>")
    return out, toc


def render_all(notes: dict) -> None:
    """모든 노트의 수식을 한 번에 KaTeX로 렌더링하고 n['html'], n['toc']를 채운다."""
    store: list = []
    pending = []
    for folder in notes.values():
        for n in folder:
            base = len(store)
            md = extract_math(n["body"], store)
            pending.append((n, md, base))
    rendered = render_math(store)
    for n, md, base in pending:
        n["html"], n["toc"] = to_html(md, rendered, 0)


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
