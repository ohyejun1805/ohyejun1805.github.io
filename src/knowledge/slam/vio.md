---
title: VIO: 카메라와 IMU로 이동량 추정
kind: 개념
source: 학부연구생
project: 학부연구생 드론, VIO 연구
project_id: lab
group: 
order: 20
summary: IMU는 빠른 움직임을, 카메라는 누적 오차를 맡는 VIO의 구조와 VINS-Mono, VINS-Fusion 같은 대표 오픈소스를 정리했습니다.
---
[이미지: VIO]
- VIO란?

Visual - inertial Odometry

시각 정보와 관성(inertial) 정보를 섞어서 내가 얼마나 이동했는지 Odometry를 계산하는 기술

Camera(사람으로 치면 눈)와 IMU(귀 평형감각)을 합쳐서 길을 찾는 것

카메라와 IMU로 상호 보완하는 관계

- IMU는?

급격한 움직임 담당,

드론이 코너를 확 돌거나, 흔들려 카메라 영상이 흔들려도 IMU로 어디로 확 꺾였는지 알 수 있다. 그렇기에, 끊임없이 위치를 알 수 있음.

- 카메라는?

IMU 때문에 생기는 drift 잡아줌.

drift : 흐르는 건데, IMU가 가만히 있는데 적분값 오차 누적 때문에 앞으로 가고 있다고 착각하면서 드론이 옆으로 새는 현상

카메라로 내 영상에 물체가 정지해있어. 드론은 정지해 있는거야! 라고 더블 체크해줌.

- IMU + 카메라

높은 주사율(IMU 덕) + 장시간 정확성 확보 가능

GPS 없는 실내에서도 정확히 위치 추정이 가능하다.

github 자료

→ [https://github.com/HKUST-Aerial-Robotics/VINS-Mono](https://github.com/HKUST-Aerial-Robotics/VINS-Mono)

→ [https://github.com/HKUST-Aerial-Robotics/VINS-Fusion](https://github.com/HKUST-Aerial-Robotics/VINS-Fusion)

Mono는 눈 1개, Fusion은 눈 2개

논문 : VINS-Mono: A Robust and Versatile Monocular Visual-Inertial State Estimator

vins-mono.pdf

[이미지: VINS-Mono 시스템 구성과 처리 과정]
1. Measurement Preprocessing

→ Camera (30Hz)

: 1초 30장, 사진 전체 다 처리하면 너무 느리니까 특징점(모서리)만 detection하고 Tracking

→ IMU (100Hz)

: 1초 100\~200번 흔들림 감지, 하나하나 다 계산하면 CPU 터지니까, 카메라가 사진 한장 찍을 때 들어온 수십개의 IMU 데이터를 하나로 압축함. VINS의 핵심 기술!

2. Initialization

내가 어디에 있는지? 중력이 어느 쪽인지 파악하는 초기화 과정

→ Vision-only SfM (Structure from Motion)

: 카메라 정보만으로 3D Map을 대충 그려봄. Scale은 모름. (앞에 있는 게 컵인지, 머얼리 있는 빌딩인지 구별 못함)

→ Visual-inertial Alignment

: 위 3D 지도와 IMU(가속도) 정보를 맞춤.

여기서 이제 Scale, 중력 방향, 센서 오차를 찾아냄.

이걸 성공하면 밑에 Initialized? yes로 넘어가는 것임.

3. Local Visual-inertial Odometry with Relocalization

→ Sliding Window

: 로봇은 기억력이 유한해 가장 최근에 찍은 10장(Keyframe)만 기억하고 나머지 버림.

새 사진이 들어오면 가장 오래된 사진을 버리는 Sliding 기법

→ Optimization-based VIO

: VIO 기반 최적화 진행

카메라가 본 위치와 IMU가 느낀 움직임 사이의 Error 를 최소화하는 답을 찾아냄.

Camera-rate Pose(정확한 위치)와 IMU-rate Pose(빠른 위치)가 여기서 출력되서 드론 제어기로 보내짐.

4. Global Pose Graph Optimization

이때부터 약간 SLAM 느낌 남.

→ Loop Detection

: 드론이 한 바퀴 돌고 왔을 때, 처음 지점이랑 똑같음을 알아차림.

→ yes → Feature Retrieval

: Database에서 옛날 정보 꺼내옴.

→ 4-DoF Pose Graph Optimization

: 전체 지도와 이동 경로를 쫙 펴서 수정함(Correction)

이 때문에 오래 날고 있어도 위치가 크게 틀어지지 않음.

[https://gsk1m.github.io/](https://gsk1m.github.io/)

김기섭 교수님 slam

[https://www.youtube.com/watch?v=dXN2E38jvQM](https://www.youtube.com/watch?v=dXN2E38jvQM)

[이미지: MSCKF, BLS with Pre-integration, Incremental Optimization]
Multi-State Constraint Kalman FIlter (MSCKF)

: 필터 기반 방식, 카메라 state를 sliding window 처럼 기억함. MSCKF로 특징점만 Null-space projection)을 써서 방정식 소거해버리고, 카메라의 퀘적을 빠르게 계산.

속도가 매우 빠름.

Batch Least Squares(BLS) with Pre-integration

: 모아둔 데이터를 Batch라고 하는데, 이 데이터들의 오차가 제일 least 한 방향으로 optimization 하는거임.

pre-integration? 사전 적분인데, IMU 센서 데이터가 너무 많이 들어오니까 사전 적분으로 IMU 데이터를 미리 합침.

Incremental Optimization (square-root information form)

: 이제 과거 데이터 계속 쌓아두면, 안좋으니까, 전체를 계산한다기 보다는 데이터가 들어올 때 바뀐 부분을 점진적으로 업데이트 하는 방향으로 감.

행렬 계산 시 Square-root 분해법을 써서 계산.

[이미지: Global frame, IMU, 카메라, 특정점의 위치와 상태 변수]
G : global frame, 절대 좌표계

카메라 + IMU : 이동하고 있는 기기, I_k는 = k시간에서의 IMU 센서, 과거(k-4)부터 현재(k)까지 내 이동 경로를 보여줌.

초록색 u : IMU 센서가 측정한 가속도, 각속도, 이걸로 드론이 어떻게 움직였는지 추측함.

pf : 고정된 특이점.

z: 카메라로 본 픽셀 데이터

xI : 현재 관성 상태, 내 회전 자세 q, 3차원 위치 p, 속도, IMU 센서 bias,

Xc: 과거 카메라 상태, sliding window로 과거 내 위치들을 기억해둠.

xf: 카메라가 보고 있는 특정점의 절대 3차원 좌표

[이미지: Gyroscope와 Accelerometer의 측정 모델 및 상태 변화]
gyroscope(각속도 측정) : 각속도에 bias, 기타 noise도 더해줌.

Accelerometer (가속도계, 선형 가속도 측정) : 가속도에, 중력성분, bias, noise 더해줌.

드론은 가만히 있어도 중력을 느낌.

q 자세변화, p 위치 변화 = 속도랑 똑같지. v 속도 변화 (여기서 중력 제거), b 변화

데이터는 특정 주기마다 가지고 와서 처리함.

그래서 k-1을 이전 데이터를 이용해 k 현재 상태를 구하는 이산 모델 xk로 변환해야 함.

[이미지: 카메라 측정 모델과 특정점의 픽셀 좌표 투영]
특정점 위치 pf를 imu 위치를 빼고 회전시켜서, imu 센서 기준으로 특정점 위치를 얻어냄.

그다음에 extrinsics (외부 파라미터, R, p) 이용해서 카메라 기준 3차원 좌표 p 구함.

보통 이제 핀홀 카메라(가까운건 크게 보이고, 먼건 작게보이는)이기 때문에 x,y 좌표에 z축 거리를 나눠서 이상적인 2차원 평면의 점 zn 만듦.

렌즈 내부 파라미터, 왜곡시켜야되지, h, 노이즈 더해서 n 최종 픽셀 좌표 zm 구함.

그래서 zm = 투영함수 h에 내 상태 xk를 집어 넣으면, 카메라 화면성으로 점이 어디에 잇는지 알 수 있고, 이 오차를 줄여 나가는게 vio 기술임.

[이미지: 확장 칼만 필터의 propagation과 update]
확장 칼만 필터에 어떻게 적용하는지

먼저 propagation(예측),이전 상태 xk-1에서 IMU 센서의 가속도와 각속도 uk-1을 미분 방정식에 넣고, 내 현재 상태와 불확실성P를 예측함. 예측이기 때문에 - 붙는거임.

카메라 측정 모델 h(xk)는 비선형인데, 칼만 필터는 선형에서만 돌아가니까, 카메라 모델을 테일러 급수를 이용해 1차 미분해서 자코비안 행렬 (Hk)를 만들어 선형화함.

update : 카메라로 찍은 특정점 zm 좌표가 있을꺼고, 여기서 내 예상 h(x\^-)를 빼서 오차 r을 구하고, 여기에 우리 칼만 게인 K를 곱해서 예측한 내 위치를 최종으로 보정한게 x\^+가 됨.

[이미지: MSCKF의 특징점 소거와 null-space projection]
특징점을 연산에서 빼버리는거.

왜 빼지? 카메라가 새로운 코너점 찍을 때마다 3차원 좌표를 가져오겠지. 1000개 추적하면, 상태 변수 3000개 생기고, 이를 계산하려면 공분산 행렬이 3000*3000임. 너무 드론에게 무거운 연산인거지.

우리는 결국 드론이 어떻게 움직였는지만 알고, 칼만필터 걸면 되는거기 때문에, 특징점을 빼고, 과거 관측 데이터들(Ik-4\~Ik-1)만 모아서 null-space projection 영공간 투영을 사용해 특정점 위치를 아예 소거해버림.

이러면 연산 효율성이 엄청 올라감.

[이미지: 자코비안 행렬과 left-nullspace projection]
관측한 z 좌표가 두개 있다고 치면,

이 측정값 안에 xk 내 로봇 궤적이랑, 돌멩이 위치 pf1 정보가 있음.

선형화, 아까 칼만 필터 넣으려면 자코비안 행렬로 선형화해서 넣어야 한다고 했었는데,

Hx: 내 로봇 상태에 대한 미분값, Hf : 특징점 위치에 대한 미분값을 곱해서 선형화를 시킴.

근데 우리는 특징점을 없애고 싶잖아. Hf*pf1이걸 없애고 싶음.

그래서 영공간 투영 (left-nullspae projection) 해서 곱해주면, 지울 수 있지

Q\^T*Hf =0 임. 그러면, 오직 내 로봇 궤적 xk와 카메라 측정값 z1,2만 남음.

[이미지: EKF, MSCKF Feats와 SLAM 특징점 처리]
IMU 센서로 데이터 빨리빨리 가져와서 EKF로 누적 오차하다가 가끔씩 들어오는 카메라 센서로 위치를 정확하게 보정함.

근데 MSCKF Feats 처럼 우리가 영공간 투영으로 특징점 지우면서 매우 가벼운 연산량, 메모리 가지는 시스템 유지가 가능한데,

이러면 slam을 못씀. 데이터에서 특정점 위치를 다 날려버리기 때문에

그래서 우리는 SLAM으로 몇가지 특징점들을 저장해둔다. → 지금 내 단계는 아닌것 같음.

[이미지: Batch Least Squares와 세 가지 오차]
MSCKF는 그냥 필터임. 지금 내 위치를 실시간으로 업데이트 하는 거야 IMU랑 카메라로,

그러면 이제 최적화를 해야겠지

그걸 BLS(Batch Least Squares)라고 한다. 모든 센서 데이터들을 모아놓고, 전체 오차를 least 시키는 optimization을 실행하는거야.

보통 cost를 계산해서 그게 argmin 되는 값을 구하지.

3가지 오차가 정의되어있음.

prior cost : 이건 내 처음 위치에 대한 오차야. 내 위치가 정말 맞나? x0’가?

inertial cost : IMU 운동학 오차, xk-1에서 IMU 가속도/각속도 uk-1을 적분해서 예측한 내 위치 fd랑, 최종적으로 계산될 내 위치 xk 가 어느 정도 오차가 있나

Feature/bearing cost : 카메라 재투영 오차

이제 카메라 화면 특정 픽셀 h(xk)에 특정점이 찍힌다고 예상했는데, 이게 실제 찍힌 zm이랑 얼마나 차이가 많이 나는가. 이게 비전 SLAM 에서 핵심이 되는 오차래

[이미지: BLS 연산량과 sliding window optimization]
이렇게 BLS를 다 담아두면, 문제가 생김.

한 데이터를 가지고 있을 때마다 cubic이 3제곱 형태로 늘어감. 그러면 당연히 실시간성이 떨어질 수 밖에 없음.

그래서 vins-fusion 이런데에서 sliding window optimizaition 사용하는거임.

sliding window optimization : 최근 N개 프레임 한 10초정도만 남겨두고, 가장 오래된 프레임은 계쏙 주변화 marginalize해서 밀어내는 방식.

incremental optimization : 계속 업데이트해나가는 방식.

[이미지: Marginalization과 keyframe 전략]
그러면 이 Marginalization(주변화)라는 것을 어떻게 할거야?

2개의 문제가 있음

무엇을 압축하냐? 수많은 데이터 중에 어떤 시점의 데이터를 지울지, 어떤 특징점 데이터를 압축할건지.

언제 압축하냐? sliding window 크기가 10개로 꽉차면 어떻게 할건지, 1m 이동할 때마다 주기적으로 할건지의 타이밍?

그래서 keyframe 전략을 씀.

카메라가 1초에 30번 찍는다고 30번 다 최적화 식에 대입하면 연산량 너무 많음.

그래서 의미 있게 이동했거나 새롭게 찍힌 사진만 keyframe으로 해서 prior로 남겨둠.

[이미지: IMU 사전 적분과 R, v, p 변화]
IMU 사전 적분이 뭐지?

제일 처음에 IMU 데이터가 카메라 보다 훨씬 많이 빨리 들어오는데,

BLS는 오차를 줄이기 위해서 과거 위치나 자세를 계속 수정해봄.

Naive use : 단순 무식하게 계산을 하는거지

출발점의 각도가 1도라도 수정되면 그 뒤에 쌓인 10개의 IMU 데이터를 re-integration 다시 적분해야 현재 위치를 구하기 때문에, 사전 적분 해야되네.

IMU 데이터는 자체는 변하지 않으니까, 이전 위치에 대한 내 상태(상대적 이동량)만 계산함.

그래서 Global 좌표계에서 적분하지 말고,  이전 프레임의 내 좌표계 기준으로 미리 사전 적분해서 큰 이동량 덩어리로 묶음.

빨간 박스 친 R 변화, v 변화, p 변화는 현재 로봇 상태가 아니기 때문에

IMU가 읽어드린 순수 데이터와 노이즈만 있고, 이걸 미리 사전 적분 해둔 다음에, 다시 계산할 필요없이 곱하기만 하면됨.

[이미지: Ccam, Cimu와 최적화 처리 순서]
Ccam : 카메라 재투영 오차

Cimu: 사전 적분 오차

순서

step 1: append factors, camera로 특정점 추적하고, 재투영 오차를 만들어서 factor에 집어넣음. IMU는 preintegrate해서 Cimu 오차 블록 만들어 factor에 집어넣음

step 2: optimize, 최적화 계산,

step3: Marginalize, 과거 데이터 압축 or 버리기, 주변화 기술을 사용해 너무 오래된 프레임과 안쓰는 데이터를 압축함.

[이미지: MAP 최적화, EKF, MSCKF와 BLS의 관계]
최적화 MAP 알고리즘 켤 때, 가우스 뉴턴 연산 한번 돌린거랑 EKF랑 수학적으로 완전히 같다.

공분산 행렬을 그대도 쓰거나, 역행렬(information)을 쓰거나 square-root(제곱근) 형태로 쓰느냐의 차이일뿐 결국 모두 같은 EKF다.

MSCKF, 영공간 투영, 왼쪽에 곱해 특정점을 완전히 지우는 것, BLS 최적화로 데이터 압축할 때 사용한 schur complement와 동일한 연산

그러면 뭘 사용해?

이론상으로 같지만, 선형화 오차 때문에 현실은 다르다.

EKF/MSCKF는 한번만 연산하기 때문에 비선형을 선형으로 펴는 과정에서 필연적으로 오차가 발생함. BLS 같은 최적화 방식은 선형화 에러를 오차를 여러번 반복해서 깎아내기 때문에 훨씬 더 정확하지.

그래서 목적에 따라 나눠써야된다. 내 드론 스펙 빵빵하면 BLS 최적화 쓰는거고,

효율성을 따지면 MSCKF (필터 기반) 쓰는거고.

[이미지: VIO의 8가지 필수 블록 outline]
8가지 필수 블록 outline

1. feature tracking and matching : 특정점 매칭, 트래킹
2. observability : 관측 가능성, 카메라와 IMU 만으로 우리가 알고 싶은 로봇의 모든 상태를 수학적으로 완벽하게 관측할 수 있나?

   예를 들면, 뭐 드론이 일직선으로 주행하면, 거리감을 예측할 수 없는 것 같은거

3. filter consistency : 필터 일관성, 오차가 큰데, 드론 스스로 완벽하다고 착각(overconfident)하면 안되기에 알고리즘이 자신의 오차를 얼마나 객관적으로 파악하고 있는지
4. degenerate motion : 퇴화 기동, 특수 기동, 뭐 특정한 방향으로만 움직일 때 알고리즘이 망가지는 현상임. 직진만 하거나 제자리에서 회전하면 IMU 특정 축에 자극이 안가기에 계산이 터짐. 이걸 소프트웨어적으로 어떻게 방어하냐
5. initialization : 초기화, 중력 방향, 초기속도, 초기 편향 어떻게 두고 할것이냐
6. calibration : 카메라 왜곡 펴기, extrinsic 카메라와 imu 간의, time sync 어떻게 일치시키지? 이게 제일 필수적임.
7. robustness : 강건성, 현실 변수들에 대한 저항력,
8. long-term navigation : 장기 주행, 센서 오차가 누적되지 않게 하는 장치, 뭐 loop closure 같은 원점으로 되돌아오면 오차 싹 줄이는 매핑 기술 포함

[이미지: Feature tracking and matching의 직접적 방법과 간접적 방법]
컴퓨터 비전, 특정점 트래킹하고 매칭하는데에는 직접 or 간접적인 방법이 있음.

- 간접적인 방법

1. geometric points or lines : 이미지 전체 처리하는게 아니고, 특정점이나 선분을 따내서 추적함.
2. KLT or descriptors : KLT는 점들이 픽셀 단위로 어떻게 움직이는지 파악하고, 추적함. 사진에 분홍선, 초록선, 파란선 그런게 이런것들임. descriptors는 특정점 뽑고 그 점 주변의 픽셀 패턴을 분석해서 다음 프레임에서 찾음.
3. RANSAC for outlier rejection : 움직이는 동적 물체를 수학적인 확률 모델로 걸러내서 버리는 알고리즘.

- 직접적인 방법

직접적인 방법은 그냥 영상 데이터 자체로 추적하는 방식으로, 요즘 패러다임이라네요.

1. intensity based cost function : 데이터 간의 명암차이로 위치 변화를 추적하는 시스템,
2. low-texture environment : 약깐 매끄러운 바닥이나 복도를 만나면 특이점이 없네? 라고 판단하는 것을 막는거임. 직접적인 방식은 미세한 명암 변화도 잡아내기 때문에 강력함.
3. 근데 이제 어떻게 project 할거냐가 문제, 픽셀 덩어리를 3차원으로 밀어놓고 다음 화면을 예측해야 하기 때문에 depth 계산이 까다로움.

[이미지: Observability와 관측 불가능한 Yaw, Translation]
상태변화 행렬과 모든 카메라 관측 행렬이 M인데,

우리가 절대 알 수 없는건 4개가 있음

Yaw, Translation : Yaw는 나침반이 없으니까 정확히 어디 방향 보고 있는지는 알 수 없음.

translation은 global 좌표를 알 수 없는거지. 뉴욕에서 띄우든, 서울에서 띄우든 센서 데이터가 똑같음. 안에 구조만 같으면, gps가 없는이상

그래서 FEJ, OC-EKF 같이 너는 절대 글로벌 좌표계를 알 수 없다고 박고 시작한대요

[이미지: Filter consistency와 측정 오차 그래프]
측정 오차는 평균이 0이어야 하고, 공분산 추정치는 실제 공분산보다 크거나 같아야한다. 작다는거는 실제 오차는 엄청 큰데, 로봇이 지금 오차가 적다고 추정하면 이상하게 흘러감.

그래서 아까 죽어도 알 수 없는 X,Y,Z,yaw 내 헤딩이랑 글로벌 좌표는 알고리즘에서 추정해도 너는 알 수 없다고 박아버리는게 필요함.

그래프는 이제 파란색 선이 저만큼 차이가 나는데, 알고리즘은 아무 이상 없다고 뜨는거야.

[이미지: Degeneracy와 네 가지 특수 기동]
degeneracy : 퇴화 현상, 아까 X,Y,Z,Yaw 4개는 태생적으로 알 수 없다고 했는데, 이번에는 어떤 특정한 움직임을 했을 때 측정 못하게 되는 4가지가 있음.

1. pure translation (회전 없이 직진만 하면) : orientation을 모름 (R, 내 절대 자세)

이러면 이제 내가 직진하고 있는 건지, shift 중인지 가속도계 데이터만으로 판단 X

2. constant acceleration (등가속도 운동) : 눈 하나로 하면 IMU 센서가 데이터를 못받아옴. 카메라는 양옆으로 뭐가 지나가도 속도를 알 수 없는거지
3. pure rotation (제자리 회전 ) : 특정점 잡는게 매우 힘들지, 특징점의 깊이를 알 수 X
4. toward the feature : 특징점으로 직진, 시야각 변화가 없어서 그 점의 depth를 못구함.

그럼 어떻게 해결해?

분명 센서가 꼬이는 순간이 오는데, 그 때 빨간색 박스 친것처럼 섣불리 내 위치를 판단하지 말고, 기다리는 거임.

[이미지: VIO initialization과 상태 초기화 과정]
initialization : 아까 측정 불가능한 4개 빼고, 로봇의 상태 15개중 11개를 초기화 하는 거임.

막 드론 8자 그리면서 흔들면서 초기화 하는건데,

문제 : 일단 빠르고 정확해야겠지. 짧으면, 초기화 상태를 정의하는게 더 어려울거고,

너무 길면, 초기화 하는동안에도 imu에는 미세한 노이즈가 계속 쌓이고, time offset error 가 커지면서 계산이 엉망이 됨.

- 그러면 실전에서는 초기화를 어떻게 할까?

1. collect a window of measurements

: 카메라를 1\~2초 정도 움직이면서 특징점들을 모음.

2. visual SFM

: 아 카메라가 대충 이 궤적으로 움직였구나를 파악함. 근데 여기서는 카메라는 scale을 모르기 때문에, 10cm인지 10m인지 구분을 못ㅎ마.

3. Pre-integrated inertial readings recover gravity and state velocities

: 사전 적분으로 scale, 속도, 중력 방향을 완벽히 알아냄.

4. refine estimates

: 비선형 최적화를 통해서 final state를 추정함.

[이미지: Calibration의 intrinsic, extrinsic, temporal 파라미터]
Calibration : 센서 간의 영점 조절이라고 생각하면 됨.

뭘 맞춰야 하는데? intrinsic, extrinsic, temporal

내부 파라미터 : 카메라 왜곡이 어느정도 되고, 초점 거리, 광학 중심점을 찾아냄. IMU도 미세한 축의 비틀림(skew)나 scale error를 교정

외부 파라미터 : 카메라와 imu 센서와의 3차원 거리, 각도 차이

temporal : 실무에서 제일 어려운 부분, 카메라는 노출을 주고 이미지를 칩으로 전송하는데 시간이 걸림, 이 때문에 imu데이터와 미세한 시간 차이가 생김, 이거를 보정 안하면 비행이 안됨.

그러면 언제 맞춰?

- offline calibration

막 체커보드 같은거 카메라 앞에두고 여기저기 흔들고, 정밀 턴테이블에 imu를 올려놓고 돌림.

많이 정확하다는 장점이 있지만, 날씨가 추워서 센서 금속판이 수축하면 세팅이 틀어진다는 단점이 있음.

- online calibration

스스로 수정하면서 비행하는 것. 강건성이 비약적으로 상승

[이미지: OpenVINS의 MSCKF, FEJ, IMU initialization과 visual tracking]
sliding window visual-inertial MSCKF

: BLS 대신 특정점 null-space로 지워버리는 MSCKF 필터 기반이라 가볍고 빠름

First-Estimate Jacobians(FEJ)

: yaw를 안다고 overconfident(착각)하지 않게 함.

static IMU initialization

: 정지 상태에서 가속도계와 중력을 이용해 11자 유도를 세팅함.

visual tracking support

: 꼬리물기인 KLT, id 부여하는 방식인 descriptor 모두 지원, stereo 카메라도 사용 가능

vio : 틀은 github openvins로 함.

센서 동기화 블록 : ov_msckf/src/run_ros.cpp

초기화 블록 : ov_core/src/init/initStatic.cpp

프론트엔드 블록 : ov_core/src/track/TrackKLT.cpp

백엔드 업데이트 블록 : ov_msckf/src/update/Update.cpp

장애물 탐지 : yolo로 객체 탐지하고, 칼만 필터로 deepsort써서 tracking함.
