"""분야별 원고.

같은 프로젝트라도 분야마다 그 분야의 이야기만 쓴다.
  vision    : 무엇을 보고 어떻게 인식했는가 (분할, 검출, 정합, 시각 오도메트리)
  robotics  : 로봇이 어떻게 움직이는가 (지도, 측위, 경로계획, 제어기 통신, 실차)
  ai        : 모델을 어떻게 만들었는가 (데이터셋, 라벨, 학습, 평가, 배포)

사실과 수치는 기본판 포트폴리오, 결과보고서, 제출한 자소서에 있는 것만 쓴다.
팀원 담당(SRE 격자 설계, A* 지역 경로계획, 하위 STM32 제어)은 본인 일로 쓰지 않는다.

그림 캡션의 {F}, 표 캡션의 {T}는 빌드할 때 '장.순번'으로 바뀐다. {root}는 상대 경로.
"""

# ── 그림 조각 ─────────────────────────────────────────────

def photo(src, alt, cap, sub="", ar="4 / 3", pos="50% 50%", kind=""):
    cls = f"ph {kind}".strip()
    sub_html = f'<span class="src">{sub}</span>' if sub else ""
    return (f'<figure><div class="{cls}" style="--ar: {ar}; --pos: {pos};">'
            f'<img src="{{root}}photos/{src}" alt="{alt}"></div>'
            f'<figcaption><span class="no">그림 {{F}}</span>{cap}{sub_html}</figcaption></figure>')


def pair(items, cap, sub="", cols=None):
    """items: (src, alt, ar, kind, tag_b, tag_text)"""
    cells = []
    for src, alt, ar, kind, tb, tt in items:
        bold = f"<b>{tb}</b>" if tb else ""
        tag = f'<span class="tag">{bold}{tt}</span>' if (tb or tt) else ""
        cls = f"ph {kind}".strip()
        cells.append(f'<div><div class="{cls}" style="--ar: {ar};"><img src="{{root}}photos/{src}" alt="{alt}"></div>{tag}</div>')
    style = f' style="grid-template-columns: {cols};"' if cols else ""
    sub_html = f'<span class="src">{sub}</span>' if sub else ""
    body = "".join(cells)
    return (f'<figure><div class="pair"{style}>{body}</div>'
            f'<figcaption><span class="no">그림 {{F}}</span>{cap}{sub_html}</figcaption></figure>')


def diagram(name, cap, sub="", dgmin="40rem", maxw=None):
    style = f' style="max-width: {maxw};"' if maxw else ""
    sub_html = f'<span class="src">{sub}</span>' if sub else ""
    return (f'<figure{style}><div class="scroll" tabindex="0" role="region" aria-label="{cap} 도식" style="--dg-min: {dgmin};">'
            f'{{dg:{name}}}</div><p class="swipe">옆으로 밀어 전체 보기</p>'
            f'<figcaption><span class="no">그림 {{F}}</span>{cap}{sub_html}</figcaption></figure>')


def table(cap, head, rows, cls="", note=""):
    th = "".join(('<th class="n">' if i else "<th>") + h + "</th>" for i, h in enumerate(head))
    trs = []
    for r in rows:
        tds = [f'<td class="k">{r[0]}</td>']
        for i, c in enumerate(r[1:]):
            after = " after" if (cls == "t-res" and i == len(r) - 2) else ""
            tds.append(f'<td class="n{after}">{c}</td>')
        trs.append("<tr>" + "".join(tds) + "</tr>")
    note_html = f'<p class="note-s">{note}</p>' if note else ""
    return (f'<section><p class="cap"><span class="no">표 {{T}}</span>{cap}</p>'
            f'<div class="scroll" tabindex="0" role="region" aria-label="{cap}"><table class="{cls}"><thead><tr>{th}</tr></thead>'
            f'<tbody>{"".join(trs)}</tbody></table></div>{note_html}</section>')


TERRAIN_PLATE = ('<figure><div class="plate-head" aria-hidden="true"><span>원본</span><span>정답</span><span>예측</span></div>'
                 '<img class="plate" src="{root}photos/p6-terrain-compare.png" alt="지형 분할 결과 세 장면. 왼쪽부터 원본 영상, 정답 라벨, 모델 예측.">'
                 '<figcaption><span class="no">그림 {F}</span>지형 분할 원본, 정답, 예측<span class="src">학습 결과 중 세 장면 발췌</span></figcaption></figure>')

KATRI_TABLE = table(
    "개선 결과", ["지표", "개선 전", "개선 후"],
    [["0–15 m 정적 장애물 재현율", "58.2%", "75.9%"],
     ["근거리 평가 정밀도", "68.2%", "80.2%"],
     ["빈 영상 1,000장당 오검출", "217.8건", "20.7건"]],
    cls="t-res",
    note="외부 시뮬레이션 bag 평가, 개선 전 ft2 best, 개선 후 ft3 last(epoch 11), 근거리 n=6,251, 0–15 m 정적 장애물 n=4,497")

# ── 프로젝트 공통 정보 ──────────────────────────────────────
PROJECTS = {
    "dispensing": ("접착제 도포 공정 디지털 트윈", "가상 설비, OPC UA와 Unity, 2026.11–12"),
    "bdd": ("BDD100K 도로 장면 분할", "차량비전 시스템, 수업 프로젝트"),
    "couv": ("Co-UV 화재 순찰 로봇", "인하이브 → 2026 Advantech AIoT Innoworks, 2026.06–12"),
    "roverx": ("ROVER-X 모래 지형 로버", "캡스톤디자인, 6인 팀, 2026-2"),
    "campus": ("캠퍼스 자율 배송 로봇", "한이음 드림업, 기가차, 5인 팀, 2026.04–10"),
    "alm": ("ALM 4륜 독립조향", "자율주행 팀장, 2026.03–09"),
    "uavugv": ("UAV–UGV 3D 지도 정합", "알파프로젝트(VIP), 4인 팀, 2026-2"),
    "gigacha": ("기가차 자율주행 동아리", "HL만도 1/5 스케일카, KATRI 경진대회, 2026"),
    "lab": ("학부연구생", "지형 분할, PX4, ROS2, OpenVINS"),
    "vla": ("VLA 로봇 연구동향 분석", "연구동향분석 포스터, 단독, 2026-2"),
}

# ── 분야 ─────────────────────────────────────────────────
SECTORS = {
    "process": {
        "dir": "process", "nav": "공정 자동화", "nav_s": "공정", "name": "공정 자동화",
        "title": "공정 자동화 포트폴리오 - 오예준",
        "desc": "가상 접착제 도포 설비를 OPC UA로 Unity 3D 화면과 이상 감지 프로그램에 연결해, 제어기가 가린 노즐 막힘을 찾아냈습니다.",
        "thesis": "접착제 도포 공정의<br>디지털 트윈과 이상 감지",
        "intro": "가상 도포 설비의 값을 산업용 통신 규격인 OPC UA로 내보내고, Unity 3D 화면에서 감시하고 조작하게 했습니다. "
                 "제어가 잘될수록 고장이 폭 뒤에 가려지는 문제를, 도포 폭과 유량 명령을 함께 감시해 풀었습니다.",
        "highlight": ("dispensing", "노즐 막힘 20회 시뮬레이션, 폭만 감시할 때와 유량 명령을 함께 볼 때의 감지", "1 → 20회"),
        "keywords": "OPC UA, Unity, 피드포워드와 PI 제어, 관리도, U-Net",
        "stack": [("연결", "OPC UA(asyncua), SQLite"), ("화면", "Unity, C#"),
                  ("제어", "피드포워드, PI, 지연 예측"), ("이상 감지", "SPC 관리도"), ("측정", "U-Net, PyTorch, ONNX, OpenCV")],
    },
    "vision": {
        "dir": "vision", "nav": "Vision", "nav_s": "Vision", "name": "Vision",
        "title": "Vision 포트폴리오 - 오예준",
        "desc": "카메라 영상 기반 주행 가능 영역 분할, 장애물 검출, 지형 분할, RGB–열화상 정합, 시각 오도메트리, 3D 점군 정합 경험.",
        "thesis": "주행 환경 인식과<br>다중 센서 정합",
        "intro": "주행 영상에서 정적 장애물을 검출하고 주행 가능 영역과 노면 유형을 분할했습니다. "
                 "RGB-D 영상으로 카메라의 상대 운동을 추정하고, 서로 다른 시점에서 취득한 3D 점군을 공통 좌표계에 정합했습니다.",
        "highlight": ("gigacha", "MORAI, 0–15 m 정적 장애물 재현율", "58.2 → 75.9%"),
        "keywords": "분할, 검출, RGB–열화상 정합, 시각 오도메트리, 점군 정합",
        "stack": [("분할, 검출", "YOLOv8n-seg, PIDNet-S"), ("기하", "ORB, PnP RANSAC, FPFH, SHOT, ICP"),
                  ("센서", "RealSense D455, RGB-D, 열화상"), ("도구", "Python, PyTorch, RTAB-Map")],
    },
    "robotics": {
        "dir": "robotics", "nav": "로보틱스/자율주행", "nav_s": "로봇/주행", "name": "로보틱스/자율주행",
        "title": "로보틱스/자율주행 포트폴리오 - 오예준",
        "desc": "LiDAR 지도와 측위, Nav2 경로계획, ROS 2–MCU 통신, 순찰 로봇과 실차 시험 경험.",
        "thesis": "이동 로봇의 측위와<br>자율주행 시스템 통합",
        "intro": "4륜 독립조향 플랫폼, 화재 순찰 로봇, 모래 지형 로버, 1/5 스케일 배송 로봇에서 "
                 "SLAM, 센서 융합, Nav2 경로계획과 ROS 2–MCU 통신을 프로젝트별로 구현했습니다.",
        "highlight": ("couv", "Co-UV, 실험실 waypoint 순찰 도달 지점", "10 / 10"),
        "keywords": "ROS 2, Nav2, FAST-LIO2, RTAB-Map, ESKF, UART",
        "stack": [("로봇", "ROS 2 Humble, Nav2, TurtleBot3"), ("지도, 측위", "FAST-LIO2, RTAB-Map, ICP, ESKF"),
                  ("센서", "Livox MID-360, RGB-D, IMU"), ("장치", "Jetson Orin Nano, STM32(UART)"),
                  ("시뮬레이션", "Gazebo, MORAI"), ("언어", "Python, C++")],
    },
    "ai": {
        "dir": "ai", "nav": "ML/AI", "nav_s": "ML/AI", "name": "ML/AI",
        "title": "ML/AI 포트폴리오 - 오예준",
        "desc": "로봇 데이터로 데이터셋과 라벨을 만들고, 학습, 평가, TensorRT 엣지 배포까지 한 경험.",
        "thesis": "로봇 인지 모델의 학습과<br>엣지 추론 최적화",
        "intro": "주행 로그에서 학습 데이터를 추출하고 주행 단위로 검증 세트를 분리했습니다. "
                 "화재 위험도 모델은 ONNX와 TensorRT로 변환한 뒤 Jetson에서 출력 오차와 추론 지연 시간을 측정했습니다.",
        "highlight": ("campus", "배송 로봇, TensorRT FP16 적용 전후 추론 시간", "38.5 → 11.2 ms"),
        "keywords": "PyTorch, 데이터셋, 라벨, 평가 설계, ONNX, TensorRT",
        "stack": [("학습", "PyTorch"), ("모델", "ResNet18, YOLOv8n-seg, PIDNet-S, MobileNetV3, GRU"),
                  ("배포", "ONNX, TensorRT, Jetson"), ("데이터", "rosbag, 센서 시간 정렬, 증강"),
                  ("분석", "SciVal"), ("언어", "Python")],
    },
}

# 각 항목: id(프로젝트), title, lead, role, keys, media[], figs[(값, 단위, 설명)], note, award
def width_errors():
    """이전 버전 시뮬레이터(제어 방식 6종) 결과. 에드워드 사본에서만 쓴다. 새 보고서 수치와 섞지 않는다."""
    trials = [("고정 출력", 2.02), ("피드포워드", 0.88), ("PI 피드백", 0.35),
              ("피드포워드 + PI", 0.23), ("피드포워드 + PI + 지연 보상", 0.18), ("적응 제어", 0.17)]
    max_error = max(value for _, value in trials)
    bars = "".join(f'<li style="--pct:{error / max_error * 100:.2f}%"><span>{label}</span><b>{error:.2f} mm</b></li>'
                   for label, error in trials)
    return ('<figure><ul class="errors">' + bars + '</ul><figcaption><span class="no">그림 {F}</span>'
            '제어 방식별 평균 도포 폭 오차<span class="src">복합 외란 시뮬레이션, 막대가 짧을수록 목표 폭에 가깝습니다.</span></figcaption></figure>')


def twin_errors():
    """새 보고서(2026.12.31) 제어 방법 5종, 8가지 상황 평균."""
    trials = [("고정 유량", 0.86), ("속도 비례", 0.48), ("카메라 보정", 0.34),
              ("속도 비례 + 카메라 보정", 0.22), ("위 방법 + 지연 예측", 0.20)]
    top = max(v for _, v in trials)
    bars = "".join(f'<li style="--pct:{v / top * 100:.2f}%"><span>{k}</span><b>{v:.2f} mm</b></li>' for k, v in trials)
    return ('<figure><ul class="errors">' + bars + '</ul><figcaption><span class="no">그림 {F}</span>'
            '제어 방법별 평균 도포 폭 오차<span class="src">8가지 상황을 10번씩, 총 400번 시뮬레이션. 막대가 짧을수록 목표 폭에 가깝습니다.</span></figcaption></figure>')


ENTRIES = {
    "process": [
        dict(id="dispensing", title="제어기가 가린 노즐 막힘 찾기",
             lead="노즐이 막혀도 제어기가 펌프를 더 세게 돌려 도포 폭은 정상으로 보입니다. 폭과 유량 명령을 함께 감시하자, 폭만 볼 때 20회 중 1회였던 막힘 감지가 20회 모두로 늘었습니다.",
             role="접착제를 5 mm 폭으로 바르는 설비를 시뮬레이션으로 만들고, 제어, OPC UA 통신, 이상 감지, Unity 3D 화면을 연결했습니다.",
             keys=["벨트 속도에 맞춰 유량을 미리 바꾸고 남은 오차를 카메라로 보정해, 평균 폭 오차를 0.86 mm에서 0.22 mm로 축소",
                   "유량 명령을 벨트 속도로 나눈 값을 관리도로 감시. 속도가 바뀌어도 정상이면 값이 같아 막힘만 드러남",
                   "막힘이 시작되고 알람까지 걸린 시간은 중앙값 13.3초. 원인은 단정하지 않고 점검 후보를 모두 표시",
                   "설비 값은 OPC UA로 1초에 10번 갱신. 10분 연속 시험에서 6,000번 갱신하는 동안 누락 0번"],
             media=[photo("dt-unity-alarm.webp", "Unity로 만든 접착제 도포 설비 3D 화면. 도포 폭은 4.95 mm로 규격 안이지만 오른쪽에 붉은 이상 감지 알람이 떠 있다.",
                          "폭은 정상, 유량은 이상", "노즐 막힘 50%를 넣은 시뮬레이션. 폭 4.95 mm에서 알람 발생", ar="16 / 9"),
                    twin_errors()],
             wide=photo("dt-blockage.webp", "관리도 두 개. 위쪽 도포 폭은 막힌 뒤에도 거의 관리한계 안에 있고, 아래쪽 유량 명령은 관리 상한을 넘어 계속 올라간다.",
                        "노즐이 막힐 때의 두 관리도", "위는 카메라가 잰 폭, 아래는 유량 명령을 벨트 속도로 나눈 값. 시험 1회의 예", ar="2142 / 1116")
                  + table("이상 감지 최종 시험", ["시험 조건", "결과"],
                          [["노즐 막힘 20회, 폭만 감시", "1회 감지"], ["노즐 막힘 20회, 폭과 유량 명령 감시", "20회 감지"],
                           ["정상 운전 20회, 일정한 속도", "오경보 1회"], ["정상 운전 20회, 매분 속도 변경", "오경보 6회"]], cls="t-res",
                          note="기준을 만든 데이터와 채점용 데이터를 나눴고, 최종 시험은 한 번만 했습니다. 속도를 자주 바꿀 때의 오경보는 남은 과제입니다."),
             note='모든 결과는 시뮬레이션이며 펌프와 재료 특성은 가정값입니다. 통신은 한 컴퓨터 안에서 시험했습니다.'),
    ],
    "vision": [
        dict(id="gigacha", title="MORAI 근거리 정적 장애물 검출",
             lead="6 m 전방에서 비스듬히 놓인 상자를 검출하지 못한 사례를 분석했습니다. 근거리와 영상 가장자리 데이터를 보강한 뒤 0–15 m 구간에서 재현율이 58.2%에서 75.9%로 상승했습니다.",
             role="KATRI 대학생 AI/SW 모빌리티 경진대회를 준비하며 MORAI 시뮬레이션 영상의 정적 장애물 검출을 개선했습니다.",
             keys=["학습 데이터에서 10 m 이내 물체는 23%, 화면 오른쪽 가장자리 물체는 0.6%뿐인 것을 확인",
                   "거리, 방위, 회전 조합으로 장애물 장면을 보강하고, 물체가 없는 빈 영상도 추가",
                   "재현율과 함께 빈 영상 1,000장당 오검출을 따로 세어 오탐 감소까지 확인"],
             media=[photo("p5-morai-detection.jpg", "MORAI 시뮬레이터 화면 위에 장애물 검출 상자를 그린 결과.",
                          "MORAI 시뮬레이션 장애물 검출 화면", ar="16 / 9", kind="dark")],
             figs=[("75.9", "%", "0–15 m 정적 장애물 재현율<br>개선 전 58.2%"), ("80.2", "%", "근거리 정밀도<br>개선 전 68.2%"),
                   ("20.7", "건", "빈 영상 1,000장당 오검출<br>개선 전 217.8건")],
             note="외부 시뮬레이션 bag 평가, 근거리 n=6,251, 0–15 m 정적 장애물 n=4,497"),
        dict(id="campus", title="캠퍼스 노면 주행 가능 영역 분할",
             lead="고가 3D LiDAR 없이 RGB-D 카메라 하나로, 보도블록, 연석, 잔디가 섞인 캠퍼스 노면에서 달릴 수 있는 영역을 픽셀 단위로 나눴습니다.",
             role="Free Path(주행 가능 영역) 데이터셋을 만들고 YOLOv8n-seg 분할 모델을 미세조정, 검증했습니다.",
             keys=["실제 캠퍼스 주행 rosbag에서 프레임을 뽑아 Free Path 라벨 구성",
                   "유사 프레임을 빼고 반전, 밝기, 노출, 블러로 증강해 476장 구성",
                   "분할 결과를 Depth 기반 격자에 올려 경로계획이 쓰는 비용으로 연결"],
             media=[pair([("r4-delivery-car.jpg", "RealSense 카메라와 적재함을 단 1/5 스케일 배송 로봇.", "228 / 305", "", "", "RealSense D455 장착"),
                          ("r4-freepath.jpg", "캠퍼스 보행로 영상 위에 주행 가능 영역을 분홍색으로 칠한 분할 결과.", "529 / 305", "dark", "", "분홍: 주행 가능 영역")],
                         "배송 로봇과 Free Path 분할 결과", "출처: 한이음 드림업 결과보고서", cols="228fr 529fr")],
             figs=[("0.612", "", "Mask mAP@0.5<br>분할 모델 검증"), ("476", "장", "Free Path 데이터<br>Train 429, Val 29")]),
        dict(id="lab", title="지형 분할 오분류 분석",
             lead="픽셀 단위 혼동 분석에서 흙길의 44%가 자갈길로 분류됐습니다. 원본 영상과 라벨을 대조해 두 클래스의 정의가 겹치는 구간을 찾았습니다.",
             role="학부연구생으로 카메라 영상의 지형을 분할해 주행 비용으로 연결하는 연구에 참여했습니다.",
             keys=["dirt의 IoU 0.06, 실제 dirt 픽셀의 44%가 gravel로 분류되는 것을 확인",
                   "원본 영상을 보니 gravel 라벨에 다져진 흙길이 섞여, 겉모습이 같은 노면이 두 클래스로 나뉘어 있었음",
                   "다져진 흙길은 dirt로 합치고, 목표인 돌길은 rocky_road로 따로 정의"],
             media=[TERRAIN_PLATE],
             figs=[("0.06", "", "dirt IoU<br>수정 전"), ("44", "%", "gravel로 분류된<br>실제 dirt")]),
        dict(id="couv", title="RGB–열화상 정합과 화재 판별", award="Advantech AIoT 대상",
             lead="RGB-D 영상의 깊이 정보를 이용해 RGB 픽셀을 열화상 영상에 재투영했습니다. 두 센서의 해상도와 화각이 달라도 같은 위치의 색상과 온도를 비교할 수 있습니다.",
             role="Co-UV 순찰 로봇에서 센서 캘리브레이션과 RGB–열화상 정합을 맡았습니다.",
             keys=["Depth로 RGB 격자를 3D로 복원한 뒤 열화상 영상에 투영해, 로봇이 움직여도 정합 유지",
                   "RGB 320×240과 열화상 32×24 원시 온도를 14×14 정합 격자에서 대응",
                   "불꽃 모양이 같아도 열이 없는 화면 속 불꽃은 위험으로 보지 않도록 두 영상을 함께 사용"],
             media=[pair([("r1-fire-real.jpg", "실제 라이터 불꽃을 비춘 카메라 화면. 위험도 0.995.", "640 / 382", "dark", "R 0.995", "실제 라이터 불꽃"),
                          ("r1-fire-screen.jpg", "태블릿 화면에 띄운 불꽃 영상. 위험도 0.000.", "640 / 382", "dark", "R 0.000", "태블릿 화면 속 불꽃")],
                         "같은 불꽃 외형, 다른 판단", "녹화 센서 데이터를 Jetson에서 재생해 추론, 출처: Co-UV 판넬")],
             figs=[]),
        dict(id="roverx", title="모래 위 RGB-D 시각 오도메트리",
             lead="모래 지형에서 휠 슬립이 발생할 때 이동 거리를 추정하기 위해 ORB 특징점과 PnP RANSAC 기반의 RGB-D 시각 오도메트리를 구현했습니다.",
             role="ROVER-X에서 필드 데이터 수집과 RGB-D 시각 오도메트리(VO) 기반 이동량 추정을 맡았습니다.",
             keys=["ORB 특징점과 PnP RANSAC으로 연속 RGB-D 프레임 사이의 움직임 추정",
                   "추적 품질 게이트로 믿기 어려운 프레임을 걸러냄",
                   "주간, 저조도, 바퀴 자국이 남은 모래 등 조건이 다른 8회 필드 주행에서 수집"],
             media=[pair([("r2-rover-day.jpg", "주간 모래 지형을 달리는 Leo Rover.", "4 / 3", "", "", "주간"),
                          ("r2-rover-dusk.jpg", "저조도 조건의 모래 지형 주행.", "4 / 3", "", "", "저조도")],
                         "모래 지형 필드 주행", "출처: ROVER-X 포스터")],
             figs=[("13,226", "", "RGB-D 프레임<br>8회 필드 주행"), ("99.4", "%", "시각 추적 성공"), ("97.3", "%", "품질 게이트 통과")]),
        dict(id="uavugv", title="시점이 다른 3D 점군 정합",
             lead="위에서 본 드론 지도와 옆에서 본 지상 로봇 지도처럼, 서로 겹쳐 보이는 부분이 적은 두 RGB-D 점군을 맞췄습니다.",
             role="정합 알고리즘 구현과 결과 비교를 맡았습니다.",
             keys=["FPFH, SHOT 같은 3D 특징 기술자는 시점 차이로 대응점이 어긋나, 10회 중 최대 4회만 허용 오차 이내",
                   "두 지도의 바닥 평면을 맞춰 탐색을 yaw, x, y로 줄이고, yaw 1°마다 FFT 상관으로 이동 후보 탐색",
                   "point-to-plane ICP로 정밀 보정해 3회 모두 같은 결과"],
             media=[photo("r3-overlay.jpg", "정합 결과 겹침. 파란 점은 UAV가 본 바닥, 주황 점은 UGV가 본 벽.",
                          "정합 결과 겹침", "파랑: UAV가 본 바닥, 주황: UGV가 본 벽, 출처: 알파프로젝트 포스터", ar="2 / 1", pos="50% 55%", kind="dark")],
             figs=[("3/3", "", "제안 방법 동일 결과"), ("4/10", "", "특징 기반 최선(SHOT)"), ("45", "s", "제안 방법 소요 시간")],
             note="허용 오차는 제안 변환 기준 0.20 m, 5° 이내(독립 정답 없음)."),
        dict(id="bdd", title="BDD100K 도로 장면 분할",
             lead="도로와 하늘은 IoU가 0.94를 넘었지만 기둥은 0.5471에 그쳤습니다. 검증 영상에서 8개 클래스의 성능을 따로 확인했습니다.",
             role="차량비전 시스템 수업에서 BDD100K 영상 7,000장으로 학습하고 1,000장으로 검증한 실험입니다.",
             keys=["영상과 픽셀 단위 라벨의 파일명 및 클래스 ID 확인",
                   "30회 학습 중 검증 mIoU가 가장 높은 26번째 체크포인트 선택",
                   "검증 mIoU는 0.8025로 과제 목표인 0.55를 넘었지만, 보도와 사람의 IoU는 모두 0.67 미만"],
             media=[table("검증 영상 1,000장의 클래스별 IoU", ["클래스", "IoU"],
                          [["하늘", "0.9494"], ["도로", "0.9491"], ["차량", "0.9284"], ["건물", "0.8640"],
                           ["식생", "0.8587"], ["사람", "0.6675"], ["보도", "0.6559"], ["기둥", "0.5471"]], cls="t-res")]),
    ],
    "robotics": [
        dict(id="alm", title="ALM 4륜 독립조향 실내 자율주행",
             lead="GNSS 수신이 어려운 실내에서 FAST-LIO2로 생성한 3D 지도를 Nav2에 연결하고, 주행 명령을 UART로 STM32에 전달했습니다.",
             role="자율주행 팀장으로 소프트웨어를 맡아, 회로, 기구설계, 제어팀과 센서 배치, 제어기 연결, 시험 조건을 협의했습니다.",
             keys=["2D 지도의 한계로 FAST-LIO2 3D 지도를 만들고, 높이 조건으로 투영한 0.05 m 격자지도를 Nav2에 연결",
                   "점검 단계를 센서 입력 → 좌표계 → 주행 명령으로 나눠 차례로 확인",
                   "상위 명령 형식을 MCU 펌웨어 규격과 대조해 UART 규격을 수정하고 송신 체인 확인"],
             media=[photo("p2-alm-robot.jpg", "ALM 4륜 독립조향 로봇. 네 바퀴가 각각 조향되는 실내 주행 플랫폼.",
                          "ALM 4륜 독립조향 로봇", pos="50% 32%")],
             wide=diagram("alm-flow", "자율주행 토픽 흐름", "Livox MID-360 → FAST-LIO2 → Nav2 → mcu_bridge → STM32, 출처: ALM 최종보고서를 재구성", dgmin="50rem"),
             figs=[("162", "만 점", "FAST-LIO2 3D 지도"), ("0.05", "m", "Nav2 격자지도 해상도")]),
        dict(id="couv", title="Co-UV 화재 순찰 로봇", award="Advantech AIoT 대상, 에어로텍 트랙 금상",
             lead="정해진 경로를 순찰하다 화재를 감지하면 멈추고 관제에 알리는 순찰 로봇을 만들었습니다.",
             role="팀장으로 Jetson의 ROS 2 환경 구축, 센서 캘리브레이션, SLAM 기반 지도 작성, Nav2 순찰과 IoT 관제 연동을 맡았습니다.",
             keys=["TurtleBot3 구동부 위에 RGB-D, 열화상, CO 센서와 MIC-711ON(Jetson Orin Nano)을 올려 ROS 2로 통합",
                   "SLAM으로 지도를 만들고 Nav2 waypoint 순찰 구성, 위험도 R ≥ 0.90이 3프레임 이어지면 순찰 정지",
                   "Gazebo에서 화재 감지 → 관제 알림과 오탐 사례를 검증한 뒤 실차 시험"],
             media=[photo("r1-couv-robot.jpg", "Co-UV 순찰 로봇 실차. TurtleBot3 구동부 위에 카메라와 센서를 얹은 노란 외피의 소형 로봇.",
                          "Co-UV 순찰 로봇 실차", "TurtleBot3 Burger, MIC-711ON, 자체 설계 외피", ar="4 / 5")],
             outcomes=[
               ("Waypoint 순찰",
                "LiDAR 지도(0.05 m 격자)에서 RViz로 순찰 지점과 도착 방향을 지정하고, AMCL 측위와 Nav2(NavFn, DWB)로 "
                "순찰한 뒤 출발점으로 돌아오게 했습니다. 실험실(21.1 × 17.0 m) 시험에서 10개 지점에 모두 도달했고, "
                "한 바퀴에 2분 18초, 도착 오차는 0.11~0.19 m로 허용 오차 0.20 m 안에 들었습니다. 복구 동작은 한 번도 필요하지 않았습니다."),
               ("화재 감지 시 순찰 정지",
                "위험도 R ≥ 0.9가 3프레임 이어지면 순찰 목표를 취소하고 멈추게 했습니다. 순찰 중 정지 시험 4회에서 모두 멈췄고, "
                "정지 결정부터 정지 메시지까지 0.40~0.48초, 정지 명령부터 실제 정지까지 0.30~0.80초가 걸렸습니다."),
               ("관제 알림",
                "WISE-IoTSuite에 MQTT/TLS로 위험도, 열화상 최고와 평균 온도, CO 농도, 로봇 위치를 2초마다 보냈습니다. "
                "RGB와 열화상 사진은 평소 10초마다, R ≥ 0.9이면 즉시 보냅니다. 관제 화면에서 위험도 추이, 최근 영상, "
                "지도 위 로봇 위치를 함께 확인합니다."),
           ]),
        dict(id="roverx", title="ROVER-X 모래 지형 측위",
             lead="고슬립 구간에서 휠 오도메트리는 9.2 m, 시각 오도메트리는 5.8 m의 이동 거리를 추정했습니다. 이 차이를 바탕으로 슬립에 따라 센서별 가중치를 조절하는 오차 상태 칼만 필터(ESKF)를 설계했습니다.",
             role="Leo Rover로 필드 주행과 데이터 수집, 센서 시간 동기화, Gazebo 시뮬레이션과 적응형 ESKF 설계를 맡았습니다.",
             keys=["바퀴–카메라 지연(−40~−60 ms)을 맞춰 바퀴 이동량과 시각 이동량을 같은 시간축에서 비교",
                   "예측한 슬립으로 바퀴 속도를 v(1 − ŝ)로 보정하는 구조 설계",
                   "적응형 ESKF가 IMU, VO, 바퀴 측정의 신뢰도를 슬립에 따라 조정하도록 설계"],
             media=[photo("r2-rover-sand.jpg", "바퀴 자국이 남은 모래 위의 Leo Rover.", "바퀴 자국이 남은 모래 위 주행", "출처: ROVER-X 포스터", pos="50% 55%")],
             figs=[("59.0", "%", "고슬립 주행의 바퀴 거리 과대<br>바퀴 9.2 m, VO 5.8 m"), ("8", "회", "필드 주행"), ("0.84–0.97", "", "주행별 바퀴–카메라<br>상관")]),
        dict(id="campus", title="배송 로봇 Costmap 융합",
             lead="영상 분할 모델이 추정한 주행 가능 영역을 깊이 기반 격자에 투영하고 셀별 비용을 갱신해 지역 경로계획에 연결했습니다.",
             role="Free Path 영역을 비전 모델로 학습시키고, 20 cm SRE 격자 비용을 설계해 분할 결과와 Costmap을 융합한 뒤, "
                  "셀별 주행 가능도를 입력으로 지역 경로계획(local path planning)까지 구현했습니다.",
             keys=["Free Path로 분류된 셀은 비용을 ×0.6으로 낮추고, 장애물 셀은 최댓값으로 올림",
                   "전방 5 m × 4 m를 25×20 셀, 0–100 주행 가능도로 표현",
                   "이 Costmap을 지역 경로계획의 입력으로 연결"],
             media=[photo("r4-costmap-path.jpg", "왼쪽은 전방 카메라 영상, 오른쪽은 0에서 100 사이 값의 Costmap 위에 파란 선으로 그린 지역 경로.",
                          "융합 Costmap과 지역 경로", "오른쪽: 0–100 Costmap 위 지역 경로(파란 선), 출처: 결과보고서", ar="1196 / 560", kind="dark")]),
        dict(id="uavugv", title="UAV–UGV 3D 지도 정합",
             lead="드론과 지상 로봇이 따로 만든 지도를 하나의 좌표계로 합쳐, 바닥과 벽이 모두 담긴 공통 지도를 만들었습니다.",
             role="RGB-D 데이터 수집과 RTAB-Map 지도 생성, 정합 알고리즘 구현, 지도 융합을 맡았습니다.",
             keys=["두 로봇이 각자 RTAB-Map으로 RGB-D 지도 생성",
                   "바닥 평면을 맞춰 6자유도 정합을 yaw, x, y 3자유도 탐색으로 축소",
                   "정합 변환으로 UGV 점군을 UAV 좌표계에 융합해 바닥, 벽, 책상을 함께 복원"],
             media=[pair([("r3-platforms.jpg", "정합 실험에 쓴 UAV 드론과 UGV 지상 로봇 플랫폼.", "756 / 1021", "dark", "", "UAV, UGV 플랫폼"),
                          ("r3-unified.jpg", "UAV 좌표계로 합친 통합 3D 지도.", "1 / 1", "dark", "", "통합 3D 지도")],
                         "플랫폼과 통합 지도", cols="756fr 1021fr")],
             figs=[("45", "s", "UAV–UGV 지도<br>한 쌍 정합 시간"), ("3/3", "", "정합 시도<br>3회 모두 성공")]),
        dict(id="gigacha", title="HL만도 1/5 스케일카 실차 디버깅",
             lead="실차에서 센서 입력부터 조향까지 한 단계씩 확인했습니다.",
             role="기가차 자율주행 동아리에서 카메라, LiDAR 인지를 학습하고, 실차에서 방향 오차를 찾아 수정했습니다.",
             keys=["영상 수신, 토픽 발행, 좌표 변환을 차례로 점검",
                   "800 m 주행에서 EKF 방향이 실제와 8~15° 틀어지는 원인을 찾아, GPS 방향을 계속 반영하도록 직접 수정. 실차 방향 편향 11.6° → 0.01°",
                   "ADC 값을 확인하며 가변저항을 조정해 바퀴 중앙값을 맞추는 작업에 참여"],
             media=[photo("p5-hlmando-car.jpg", "HL만도 1/5 스케일 자율주행 실차.", "HL만도 1/5 스케일카", pos="50% 82%")],
             figs=[]),
        dict(id="lab", title="PX4 드론 Offboard 제어",
             lead="ROS 2에서 드론에 직접 명령을 보내 정해진 궤적으로 날리는 코드를 작성했습니다.",
             role="학부연구생으로 드론 제어와 시각–관성 센서융합을 공부했습니다.",
             keys=["PX4, ROS2 Offboard 모드로 원주, 사각 비행 C++ 코드를 구현하고 시뮬레이션으로 확인",
                   "OpenVINS의 특징점 추적, IMU 상태 전파, MSCKF 업데이트 구조 학습"],
             media=[], figs=[]),
    ],
    "ai": [
        dict(id="couv", title="멀티모달 화재 위험도 모델", award="Advantech AIoT 대상",
             lead="RGB 영상과 열화상, CO 농도를 융합해 화재 위험도 R을 0–1 범위로 추정하는 시계열 모델을 학습했습니다. Jetson에서 추론 시간 중앙값은 33 ms였습니다.",
             role="AIoT 단계에서 위험도 모델 학습과 TensorRT 배포를 맡았습니다.",
             keys=["실제 순찰 rosbag에 가상 화원, 오탐 장면을 합성하고, 위험 단계별 R로 라벨링해 학습",
                   "ONNX를 거쳐 TensorRT 엔진으로 변환하고, PC 출력과의 최대 차이가 8e-7 이내인지 확인한 뒤 배포",
                   "학습에 쓰지 않은 1,370개 구간에서 평균 절대오차 0.0277 확인"],
             media=[pair([("r1-fire-real.jpg", "실제 라이터 불꽃을 비춘 카메라 화면. 위험도 0.995.", "640 / 382", "dark", "R 0.995", "실제 불꽃"),
                          ("r1-fire-screen.jpg", "태블릿 화면에 띄운 불꽃 영상. 위험도 0.000.", "640 / 382", "dark", "R 0.000", "화면 속 불꽃")],
                         "같은 불꽃 외형, 다른 판단", "녹화 센서 데이터를 Jetson에서 재생해 추론")],
             wide=diagram("couv-risk", "위험도 추정 네트워크 구조", "MobileNetV3-Small, 열화상 인코더, 1D conv → 공간 융합 → GRU, 출처: Co-UV 판넬"),
             figs=[("1.03", "M", "모델 파라미터"), ("33", "ms", "Jetson 추론 중앙값"), ("0.0277", "", "미학습 1,370구간<br>평균 절대오차")]),
        dict(id="roverx", title="시각 오도메트리 기반 휠 슬립 예측",
             lead="카메라가 본 앞 지형으로 바퀴 슬립을 미리 예측하는 회귀 모델을, 수작업 라벨 없이 학습했습니다.",
             role="ROVER-X에서 시간 동기화와 VO 기반 슬립 라벨 생성, ResNet18 학습, 평가를 맡았습니다.",
             keys=["VO 이동량과 바퀴 이동량을 비교해 프록시 슬립 라벨 s ≈ 1 − Δd(VO) / Δd(바퀴)를 자동 생성",
                   "0.5–2.0 m 앞 지형 영상을, 나중에 바퀴가 그 지점에 닿는 시점의 슬립과 짝지어 ResNet18 회귀 학습",
                   "인접 프레임이 섞이지 않게 주행 단위로 나누고, 3개 시드 평균을 상수 예측 기준선과 비교",
                   "파일럿 예측기는 아직 기준선을 넘지 못해, 독립 변위 기준과 라벨 개선을 다음 실험으로 설정"],
             media=[],
             wide=diagram("roverx-pipe", "데이터 수집부터 슬립 예측까지", "시간 정렬 → VO → 프록시 라벨 → 앞 지형 연결 → ResNet18", dgmin="52rem"),
             figs=[("7,342", "", "자동 생성한<br>슬립 라벨"), ("13,226", "", "RGB-D 프레임"), ("3.7", "초", "1 m 앞 지형의<br>선행 시간")]),
        dict(id="gigacha", title="검출 모델 데이터 보강과 평가 설계",
             lead="모델 구조를 바꾸기 전에 학습 데이터 분포부터 확인하고, 부족한 장면을 채웠습니다.",
             role="KATRI 경진대회용 MORAI 장애물 검출 모델의 실패 원인을 분석하고 재학습했습니다.",
             keys=["미검출 장면과 학습 데이터의 거리, 위치 분포를 비교: 10 m 이내 23%, 오른쪽 가장자리 0.6%",
                   "거리, 방위, 회전 조합으로 데이터를 보강하고, 오검출을 줄이려 빈 영상 추가",
                   "인접 프레임이 섞이지 않도록 bag 단위로 나누고, 별도 평가 bag에서 비교"],
             media=[KATRI_TABLE], figs=[]),
        dict(id="campus", title="분할 모델 미세조정과 엣지 가속",
             lead="주행 영상으로 YOLOv8n-seg를 미세조정하고 TensorRT FP16을 적용해 추론 지연 시간을 38.5 ms에서 11.2 ms로 단축했습니다.",
             role="캠퍼스 배송 로봇에서 Free Path 데이터셋 구축, YOLOv8n-seg 미세조정, 검증, 추론 가속을 맡았습니다.",
             keys=["rosbag 300장에서 유사 프레임 110여 장을 빼고 증강해 476장(Train 429, Val 29) 구성",
                   "YOLOv8n-seg 미세조정, Mask mAP@0.5 0.612",
                   "ONNX Runtime으로 바꾸자 Costmap 발행 주기가 13.5% 떨어져, TensorRT FP16으로 전환"],
             media=[],
             wide=diagram("campus-pipe", "데이터셋에서 Costmap까지", "SRE 격자 설계와 A* 경로계획은 팀원 담당, 출처: 결과보고서를 재구성"),
             figs=[("476", "장", "Free Path 데이터셋"), ("0.612", "", "Mask mAP@0.5"), ("3.4", "배", "TensorRT FP16 가속<br>38.5 → 11.2 ms")],
             note="TensorRT FP16 추론 시간은 Jetson AGX Orin급 환경 기준이며, 정확도 손실은 0.5% 이내입니다."),
        dict(id="lab", title="지형 분할 학습과 라벨 정의 수정",
             lead="성능이 낮은 원인을 모델 구조가 아니라 라벨 정의에서 찾았습니다.",
             role="학부연구생으로 GOOSE, GOOSE-Ex 데이터로 PIDNet-S를 학습하고 결과를 분석했습니다.",
             keys=["클래스별 IoU에서 dirt만 0.06으로 낮은 것을 확인",
                   "혼동 분석으로 실제 dirt의 44%가 gravel로 예측되는 것을 찾고, 원본 영상에서 라벨이 섞인 원인 확인",
                   "gravel의 다져진 흙길을 dirt로 통합하고 목표 돌길을 rocky_road로 새로 정의"],
             media=[diagram("lab-class", "클래스 정의 수정 전후", dgmin="30rem")], figs=[]),
        dict(id="dispensing", title="처음 보는 바탕에서도 도포 폭 재기",
             lead="첫 모델은 배운 조건에서는 정확했지만 처음 보는 바탕을 접착제로 봤습니다. 학습 사진과 모델의 시야를 함께 넓혀, 새로 만든 시험 사진 150장에서 폭 오차를 2.97 mm에서 0.20 mm로 줄였습니다.",
             role="사진에서 접착제 영역을 찾아 폭을 재는 U-Net을 학습하고, 색상 방식과 같은 시험 사진으로 비교했습니다.",
             keys=["1차 모델이 틀린 사진을 보고, 학습 사진의 바탕에 선명한 색이 없어 색만 보고 배운 것으로 판단",
                   "바탕색, 무늬, 조명을 무작위로 바꾼 1,500장을 추가하고, 간격을 벌린 합성곱으로 모델이 보는 범위를 확대",
                   "효과를 나눠 확인. 검증 오차는 사진만 넓혔을 때 0.914 mm, 시야도 넓혔을 때 0.135 mm",
                   "1차 모델을 제어기에 연결하면 폭을 잘못 읽어 접착제가 끊겼고, 2차 모델은 합격 범위를 유지"],
             media=[photo("dt-unet.webp", "초록과 하늘색 바탕의 합성 사진 네 장. 1차 모델은 바탕까지 접착제로 칠했고 2차 모델은 접착제만 칠했다.",
                          "1차와 2차 모델의 차이", "위부터 사진, 1차 모델, 2차 모델. 노란 영역이 접착제로 본 부분", ar="2142 / 1716"),
                    table("시험 사진의 폭 오차(RMSE, mm)", ["조건", "색상 방식", "1차 U-Net", "2차 U-Net"],
                          [["기본 조건, 100장", "0.153", "0.021", "0.012"], ["학습에 없는 무늬와 조명, 150장", "2.48", "2.97", "0.20"]], cls="t-res")],
             note='사진은 모두 합성 이미지이고 실제 카메라로는 시험하지 않았습니다. 150장 중 2장은 0.5 mm 넘게 틀렸습니다.'),
        dict(id="vla", title="VLA 로봇 연구동향 분석", award="장려상",
             lead="영상, 언어 지시를 로봇 행동으로 바꾸는 VLA 연구 488편을 SciVal 데이터로 분석했습니다.",
             role="연구동향분석 포스터를 단독으로 작성했습니다. 인접 분야인 AI 로봇 매니퓰레이션 3,355편과 비교했습니다.",
             keys=["OpenVLA, pi0 같은 공개 범용 모델 공개 직후 연구가 급증했고, 후속 연구는 이를 기준선으로 기능을 더하는 구조",
                   "LIBERO에서 95% 이상인 모델도 교란 조건에서는 30% 미만으로 떨어진다는 보고가 있어, 실제 로봇 검증이 차별점",
                   "시연 데이터 부족은 World Model 합성 데이터로 보완하는 흐름"],
             media=[diagram("vla-bars", "연도별 VLA 로봇 논문 수(편)", "2026*은 11월 초 기준 부분 연도, 출처: SciVal", dgmin="0", maxw="26rem")],
             figs=[("488", "편", "분석 논문<br>2021–2026"), ("7.47", "배", "논문 수 증가<br>2024→2025"), ("2.70", "", "FWCI<br>세계 평균의 2.7배")]),
    ],
}


# ── 지원처별 사본 ──────────────────────────────────────────
# projects/<slug>/ 아래에 분야 페이지와 프로젝트 페이지를 통째로 따로 만든다. 사이트 어디에도 링크하지 않는다.
# order: 프로젝트 순서, highlight: 분야 페이지의 대표 결과 표시 여부, overrides: 프로젝트별로 바꿀 필드.
VARIANTS = {
    "vacatio": dict(
        sector="robotics",
        order=["couv", "alm", "campus", "gigacha", "lab", "uavugv", "roverx"],
        highlight=False,
        overrides={},
    ),
    "rapportlabs": dict(
        sector="ai",
        # 이력서 업무역량과 같은 순서: 데이터 분포, 라벨, 평가. 로봇은 배경으로만 쓰고 ML 작업 단계로 소개한다.
        order=["gigacha", "lab", "couv", "campus", "roverx", "dispensing", "vla"],
        highlight=False,
        sector_over=dict(
            title="ML 포트폴리오 - 오예준",
            desc="데이터 분포 분석, 라벨 설계, 누수 없는 평가 분할로 모델 성능 문제의 원인을 찾은 ML 프로젝트.",
            intro="공개 데이터셋이 없는 문제에서 데이터와 라벨을 직접 만들어 모델을 학습했습니다. "
                  "성능이 낮을 때는 모델 구조를 바꾸기 전에 데이터 분포, 라벨 정의, 평가 방식 순서로 원인을 찾았고, 프로젝트도 그 순서로 정리했습니다.",
            keywords="데이터 분포 분석, 라벨 설계, 평가 분할, 실패 사례 분석, PyTorch",
            stack=[("학습", "PyTorch"), ("모델", "ResNet18, YOLOv8n-seg, PIDNet-S, MobileNetV3, GRU, U-Net"),
                   ("데이터", "분포 분석, 데이터 보강, 합성 데이터, 자동 라벨 생성"),
                   ("평가", "혼동 행렬, 시퀀스 단위 분할, 기준선 비교, 미학습 구간 평가"),
                   ("배포", "ONNX, TensorRT, 변환 전후 출력 비교"), ("언어", "Python")],
        ),
        # 분야 페이지보다 사진을 많이 보여 준다. 다른 분야 페이지와 제안서에 있던 사진을 가져온다.
        overrides={
            "gigacha": dict(
                title="데이터 분포 분석과 보강",
                lead="정면 장면 위주로 학습한 장애물 검출 모델이 비스듬한 장애물을 놓쳤습니다. 실패 사례를 학습 데이터 분포와 비교해 부족한 구간을 채웠습니다.",
                role="KATRI 경진대회 장애물 검출 모델의 실패 원인을 분석하고, 데이터를 보강해 다시 학습했습니다.",
                keys=["미검출 사례를 모아 학습 데이터의 거리, 위치, 방향 분포와 비교: 10 m 이내 물체 23%, 화면 오른쪽 가장자리 0.6%",
                      "부족한 거리, 방위, 회전 조합을 채우고, 오검출을 줄이려 물체가 없는 영상을 함께 추가",
                      "앞뒤 프레임이 섞이지 않게 녹화 단위로 나눈 별도 평가 데이터에서 재현율, 정밀도, 오검출을 비교"],
                media=[photo("p5-morai-detection.jpg", "MORAI 시뮬레이터 화면 위에 장애물 검출 상자를 그린 결과.",
                             "MORAI 시뮬레이션 장애물 검출 화면", ar="16 / 9", kind="dark"), KATRI_TABLE],
                proj=("KATRI 대학생 AI/SW 모빌리티 경진대회", "장애물 검출, MORAI 시뮬레이션, 2026.07–10")),
            "lab": dict(
                title="라벨 노이즈 진단과 클래스 재정의",
                proj=("인하대학교 CORA Lab 학부연구생", "지형 분할, GOOSE 데이터셋, 2025.12–2026.09"),
                lead="흙길 클래스만 IoU가 0.06으로 낮았습니다. 혼동 행렬로 원인을 추적해 모델이 아니라 라벨 정의에서 찾았습니다.",
                media=[photo("p6-terrain-compare.png", "지형 분할 결과 세 장면. 왼쪽부터 원본 영상, 정답 라벨, 모델 예측.",
                             "원본, 정답 라벨, 예측 비교", "흙길과 자갈길이 섞여 보이는 구간", ar="1111 / 1108")],
                gallery=[("terrain0.webp", "노면 유형별 분할 결과", "숲길과 흙길의 RGB 원본과 클래스별 분할 마스크 비교"),
                         ("terrain1.webp", "주행 장면의 마스크 투영", "포장도로, 식생, 흙길과 장애물의 분할 결과를 원본 영상에 중첩")]),
            "couv": dict(
                lead="RGB 영상, 열화상, CO 농도 시계열을 융합해 0–1 위험도를 예측하는 모델을 학습하고, 학습에 쓰지 않은 1,370개 구간에서 따로 평가했습니다.",
                keys=["실제 순찰 데이터에 가상 화원과 헷갈리기 쉬운 장면(핫팩, 화면 속 불꽃, 손전등)을 합성해 학습",
                      "학습에 쓰지 않은 1,370개 구간에서 평균 절대오차 0.0277",
                      "ONNX, TensorRT로 변환한 뒤 원래 모델과의 출력 차이가 8e-7 이내인지 확인하고 배포"],
                gallery=[("couv-test-lighter.webp", "라이터 불꽃", "실제 불꽃은 위험도 1.000"),
                         ("couv-test-torch.webp", "토치 불꽃", "실제 불꽃은 위험도 1.000"),
                         ("couv-test-hotpack.webp", "핫팩", "뜨겁지만 불꽃이 아닌 열원은 위험도 0.352"),
                         ("couv-test-screen.webp", "화면 속 불꽃", "노트북 화면에 띄운 불꽃 영상은 위험도 0.000"),
                         ("couv-test-flashlight.webp", "손전등", "밝은 빛만 있는 장면은 위험도 0.000"),
                         ("couv-test-hand.webp", "손", "체온 정도의 열원은 위험도 0.000"),
                         ("couv-timeseries.webp", "순찰 4회차 시계열", "위에서부터 위험도, 최고 온도, CO, 이동, 열화상 프레임. 빨간 선이 정지 시점"),
                         ("couv-model-arch.webp", "모델 구조", "센서별 인코더, 열화상 기준 공간 융합, 시간 집계 후 위험도 출력"),
                         ("p4-rgb-thermal.jpg", "RGB와 열화상 정합", "RGB 영상 위에 열화상 온도를 겹친 화면"),
                         ("couv-real-stop.webp", "실차에서 순찰 정지", "주행 중 라이터 불꽃을 감지해 순찰을 멈춘 화면")]),
            "campus": dict(
                title="분할 모델 미세조정과 배포 후 재측정",
                proj=("캠퍼스 자율 배송 로봇", "한이음 드림업, 5인 팀, 2026.04–10"),
                lead="주행 영상으로 데이터셋을 만들어 분할 모델을 미세조정했습니다. 더 빠를 거라 생각한 실행 방식이 실제 장비에서는 느린 것을 측정으로 확인하고, TensorRT로 바꿔 38.5 ms를 11.2 ms로 줄였습니다.",
                media=[pair([("r4-delivery-car.jpg", "RealSense 카메라와 적재함을 단 1/5 스케일 배송 로봇.", "228 / 305", "", "", "배송 로봇"),
                             ("r4-freepath.jpg", "캠퍼스 보행로 영상 위에 주행 가능 영역을 분홍색으로 칠한 분할 결과.", "529 / 305", "", "", "주행 가능 영역 분할")],
                            "배송 로봇과 분할 결과", cols="228fr 529fr")],
                gallery=[("r4-costmap-path.jpg", "분할 결과를 쓴 Costmap", "왼쪽은 전방 카메라 영상, 오른쪽은 0–100 Costmap 위 지역 경로")]),
            "roverx": dict(
                title="자동 생성 라벨로 슬립 회귀 학습",
                lead="사람이 라벨을 달 수 없는 바퀴 슬립을, 시각 오도메트리로 라벨을 자동 생성해 회귀 모델로 학습하고 상수 예측 기준선과 비교했습니다.",
                media=[pair([("r2-rover-day.jpg", "주간 모래 지형을 달리는 Leo Rover.", "700 / 871", "", "", "주간 주행"),
                             ("r2-rover-dusk.jpg", "저조도 조건의 모래 지형 주행.", "700 / 871", "", "", "저조도 주행")],
                            "데이터를 모은 모래 지형 주행")],
                gallery=[("r2-rover-sand.jpg", "바퀴 자국이 남은 모래", "슬립이 생기는 고슬립 구간")]),
            "vla": dict(
                media=[photo("vla-poster.webp", "VLA 로봇 연구 488편의 동향을 분석한 포스터 전체.",
                             "연구동향분석 포스터", "포스터 경진대회 장려상", ar="1400 / 1980")]),
            "dispensing": dict(
                title="합성 데이터로 분할 모델 평가",
                # 제출한 이력서와 맞춘 이전 버전 시뮬레이터 결과. 새 보고서 수치와 섞지 않는다.
                proj=("접착제 도포 시뮬레이터", "가상 설비, 합성 영상 기반 검증"),
                lead="도포 폭의 평균 절대 오차(MAE)는 HSV가 0.083 mm로 U-Net보다 0.006 mm 작았습니다. 반면 최대 오차는 HSV가 2.56 mm, U-Net이 0.22 mm였습니다.",
                role="가상 카메라로 영상과 정답 마스크를 함께 생성하고, 경량 U-Net과 OpenCV 채도 임계값 방식을 동일한 합성 시험 영상 70장으로 평가했습니다.",
                keys=["벨트와 제품, 접착제를 픽셀 단위로 구분해 도포 폭과 끊김 길이를 계산",
                   "그림자 때문에 접착제 경계를 놓치는 경우를 확인하고 큰 오차에 민감한 RMSE를 함께 비교",
                   "U-Net을 ONNX로 변환한 뒤 변환 전후 픽셀 판정이 일치하는지 확인"],
                note='실제 설비 영상은 학습과 평가에 사용하지 않았습니다.',
                media=[photo("disp4.webp", "왼쪽부터 원본, 정답, HSV, 적응형 기법, U-Net의 분할 결과.",
                             "분할 알고리즘 비교", ar="1920 / 864")],
                gallery=[("disp2.webp", "합성 학습 데이터", "제품 색상과 조명, 접착제 형상 및 끊김 조건을 달리한 가상 영상"),
                         ("disp3.webp", "U-Net 학습 곡선", "에포크별 학습 및 검증 손실과 검증 IoU의 변화"),
                         ("disp5.webp", "HSV 임계값 방식의 오류", "어두운 배경에서의 오검출과 반사광에 의한 접착제 영역 누락"),
                         ("disp6.webp", "그림자 구간의 경계 검출", "저조도 도포 영상과 정답, HSV, U-Net의 경계 추정 결과")]),
        },
    ),
}
