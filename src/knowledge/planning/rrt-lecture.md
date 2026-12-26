---
title: RRT: 경로 탐색 강의노트
kind: 알고리즘
source: 학부연구생
project: 학부연구생 드론, VIO 연구
project_id: lab
group: 
order: 10
summary: 무작위 샘플로 트리를 넓혀 경로를 찾는 RRT의 원리와 관련 확률 개념을 강의를 들으며 정리했습니다.
---
48p.

- RRT란?

Rapidly - exploring Random Tree

핵심 아이디어는 C-space를 점진적으로 탐색하는 구조.

*C-space : configuration space , 로봇이 설정한 구간

1. RRT는 early iterations(초기 탐색 반복)로 unexplored parts(탐험하지 않은 구간)을 빠르게 도달한다.
2. 결국 space 안에 어떤 point든 도달할 수 있다. dense in the limit(시행 횟수를 무한대로 한다면)

[이미지: RRT 탐색 과정]
49p

- RRT는 어떤 algorithm으로 growing towards the goal 하는가?

[이미지: Goal-biased RRT algorithm]
RRT를 goal biased 된 걸 코드 흐름을 나타냄.

- input

qstart: 시작지점

qgoal : 목표지점

n : 시행 횟수

알파 : 한번 시행 할 때 뻗을 수 있는 거리

베타 : 목표 지점을 바로 선택할 확률 (0.05~0.1씀)

- output

T = (V,E) 완성된 트리

1줄 initialize , V에 qstart 넣고, 간선 E는 공집합.

2줄 n번 시행해서

3줄 베타 확률로 랜덤 좌표 대신 goal 지점을 타겟으로 설정함.

4줄 1-베타 확률은 그냥 Q(맵 전체 공간)에 아무 곳이나 타겟 지점 잡음.

5줄 V에서 qtarget과 가장 가까운 이웃은 잡고 qnear라고 함.

6줄 near에다가 크기 1인 방향 벡터 $(qtarget-qnear)/|qtarget-qnear|$ 에 stepsize 곱해서 뻗어나간 지점을 qnew로 잡음.

7줄 만약에 qnew가 Qfree (맵에서 자유지점에 있으면) V에 qnew 넣고, 간선에 qnear부터 qnew 선을 포함시킴.

50p

- 좀 더 formal RRT Algorithm

[이미지: RRT의 xrand, xnear, xnew 및 steer]
이 그림은 어느정도 path가 나와있는 것

xrand는 그냥 랜덤으로 정한 목표 끝점이다. 허공에 찍힌 화살표 끝점인데, 우리는 저기를 바로 갈 수 없으니까. xrand에 가장 가까운 점 xnear을 잡고 stepsize eta만큼만 이동해서 xnew(steer)로 간다. 만약에 Qfree에 있으면 경로 추가하는것임.

[이미지: Formal RRT Algorithm]
- input (require)

xstart, g(goal region), Qfree, stepsize eta, iteration 반복횟수 N, goal-biased 확률 pgoal.

1줄 initTree T에 xstart 넣고

n번 돌리는데

xrand 를 지정하는데, pgoal 확률로 목표지점으로 샘플되고, 랜덤 확률로 Qfree 지역 안에서 rand 를 지정한다.

4줄 xnear 설정, NEAREST( T(내 점들), Xrand) 내 목표 방향 넣으면 가장 가까운 점 xnear를 설정할 수 있음

5줄 xnew설정 STEER(xnear,xrand, stepsize) 넣으면 xrand 방향으로 xnear에서 stepsize만큼 뻗은 곳으로 xnew 저장됨.

6줄 만약에 xnear에서 xnew 간선이 collisionfree이면, xnew(vertex 꼭짓점) T에 추가하고, edge (xnear,xnew) 저장.

8번~ xnew가 goalreached 되면, 경로 반환, 트리랑. xnew 골지점.

52p

- number of search trees

트리를 탐색하는 지점의 수.

[이미지: single tree, Bidirectional, multi-directional 비교]
(a) single tree : 출발 지점에서만 tree 생성.

(b) Bidirectional : goal지점 init지점 두 곳에서 tree가 뻗어나감.

(c) multi-directional : challenging problems 특정할 때 쓰는 방법임. goal지점과 init지점에서 트리를 생성할 뿐만 아니라, 중간에 중요한 경유점(via-point)에서도 tree 생성함.

chapter 5. Robot navigation

PLANNING UNDER DIFFERENTIAL CONSTRAINTS

differential constraints 다른 제약조건. 로봇마다의 제약조건을 고려한 robot navigation planning 에 대해서 언급.

55p

- Local Planner : Non-holonomic planning

[이미지: Local Planner 및 Non-holonomic planning]
이젠 차를 고려할 것임.

자동차나 대부분 로봇은 Non-holonomic 임. 전방향으로 이동이 불가능함.

그래서 이전까지는 그냥 점과 점 이어서 path 찾는 linear local planner였음. 고려해야할 것이라고 obstacles 밖에 없었지.

이제는, 많은 로봇이 non-holonomic이기에, kinematics, dynamics 같은 positional constraints가 아닌 constraints를 고려한다.

그래서 단순한 선만 긋는 geometric planning (기하학적 계획) 에서 확장시키는 것임. 미분 방정식(운동 방정식)을 고려해서 실제 로봇이 따라갈 수 있는 제어 입력 u를 찾는 것임.

56p

Local Planner : Non-holonomic motion

- Possible solutions

가능한 솔루션들을 소개. 안되는 이유

1. PRM

   Probabilistic Roadmaps의 한계

   PRM은 샘플링 된 두 점을 연결해야함.

   PRM은 이 두 점을 연결하는데 수천 번 시도해야되는데, 그 때마다 복잡한 제어 문제(어떻게 핸들을 꺾고 속도를 조절해야 저 위치와 각도에 도착하나)를 풀어야 하기에 계산 비용이 너무 커서 impractical(비현실적)임.

2. Randomized Potential Fields

   목적지는 인력으로 땡기고, 장애물을 척력으로 정의해서 이동하는 방식.

   obstacles, kinematic,differential,dynamic constraints를 고려해서 heuristic potential function을 선택하는 것이 매우 힘듬.

3. RRT

   RRT는 코 앞에 제어만 정의하면 되기에 더 좋음.

   바로 non-holonomic planning을 직접적으로 적용하기 좋음.

   RRT는 정확히 두점을 완벽하게 연결할 필요가 없기에. 단순히 입력을 넣고 결과를 보는 초기값 문제만 반복하면 되서 non-holonomic system을 directly applied할 수 있다.

57p

- RRT

[이미지: RRT와 Two-Point Boundary Value Problem]
RRT에서 두 점 init과 goal 지점을 연결하여 굳이 높은 연산량을 요구하는 방법에 대해서 알아보는것임.

이거를 Two-Point Boundary Value Problem (BVP, 양단 경계값 문제)라고 부름.

현재 상태 xI에서 t초 후 xg 목표 까지 보내고 싶을 때 어떤 제어 ut가 필요한지(핸들 얼마나 꺽고, 엑셀 얼마나 밟을지)에 대해서 연산하는 것이 BVP임.

Reachability analysis, optimal control 기법 등이 두 점을 연결하는 미분방정식의 해를 구하는 알고리즘에 쓰임.

problem

1. 계산 비용이 너무 비쌈. 트리 확장할 때마다 수천번 BVP해야 해서 무거움.
2. long solution : 기계적으로 두 점을 잇는 곡선을 찾다 보니. 최적 경로가 안나오고 비효율적인 경로가 나올 확률이 굉장히 높음.

58p

- Rapidly - exploring Rand Trees

solution 제시함.

goal 쪽으로 가는 대략적 도달을 허용하는 것임.

이 전에 57p에서 제시했던 솔루션은 점과 점을 잇고 제어를 계산하는 방식이었다면, 이번에는 가능한 제어들을 뽑고, 목표에 제일 접근하는 제어를 선택하는 방식으로 함.

[이미지: 제어 입력에 따른 feasible local paths]
자동차면 steering angle(핸들 조향), acceleration을 랜덤하게 뽑고,

드론이라면 thrust(추력), Yaw rate(회전) 등을 뽑음.

그러면 이제 여러 가지 제어를 선택했을 때 일정 시간동안 로봇이 실제로 이동하는 feasible local paths(물리적으로 가능한 경로)들 중에 target configuration과 가장 가까워지는 ut를 선택해서 트리를확장함.

59p

[이미지: planning problem with dynamics]
- planning problem with dynamics

상태 공간 방정식 f, 로봇의 상태 x와 제어 입력 u

RRT는 두 점을 먼저 잇는 직선 경로(steering)를 쉽게 알 수 있다고 가정함.

이건 근데, holonomic의 경우이고,

자동차처럼 동역학 제약이 있으면, 제어 입력 u를 계산하는 과정이 매우 복잡해서 역으로 제어를 계산하는것이 매우 어려움.

그래서 목표 지점으로 가는 제어 입력을 계산하는 방식이 아닌,

랜덤하게 입력 제어(u)를 뽑고, 일정 시간 델타 만큼 시뮬레이션을 돌려본다음.

xnew를 구함. 동역학 적분 함수에, xsel 현재 트리에서 선택된 노드, 랜덤 제어 입력 u를 넣고.

그래서 우리는, 랜덤한 목표 지점 xrand에 정확히 도달하는 것을 포기하고, 여러 제어 입력을 시뮬레이션 해보고(rollout), 목표 지점 방향에 get closest하는 control trajectory(제어 궤적)을 선택해서 tree를 확장시킴.

p60

- Algorithm : Kinodynamic RRT (Forward Propagation)

[이미지: Kinodynamic RRT (Forward Propagation) Algorithm]
Jm는 cost function, Jm이 xm과 xtarget 간의 거리로 정의되어 있음.

M은 rollout 횟수

xsel은 T에서 tree에서 xtarget의 가장 가까운 놈으로 잡음.

um은 랜덤 제어 중 하나.

xm은 적분한거지 xsel에서 um 제어로 step bounds 한거.

만약 xm이 free변 Jm에 xm,xtarget 경로를 추가.

만약 Jmin 최소 cost보다 Jm이 작으면, 이 경로계획을 저장하는거고.

이거 반복해서 xbest를 찾으면 T에 xbest 저장

xbest가 goal에 도착하면 path를 반환

61p

- rrt 장단점

[이미지: RRT 장단점]
동역학을 자연스럽게 처리. 제어를 계산할 필요 없이 일단 랜덤값 제어 넣는 방식.

정확한 start와 goal 지점의 connection이 필요없다는 장점.

토크 제한, 속도 제한 등 물리적 한계를 시뮬레이션 단계에 바로 적용 가능.

단점은. 좋은 적분이 필요하고, 충돌 체킹을 잘해야함.

단순히 유클리드 거리가 가깝다고 가까운 것이 아니죠. lidar 할 떄 마할라노비스 거리 썼던 것처럼. 따라서 LQR distance 이런거 써야되는 단점이 잇음.

rollouts을 늘리면, 더 좋아지만 느려지는 단점이 있음.

64p~

Chapter 5. Robot navigation : OPTIMALITY AND GUARANTEES 최적성과 안정성.

65p

[https://www.youtube.com/watch?v=FAFw8DoKvik](https://www.youtube.com/watch?v=FAFw8DoKvik)

PRM(그리고 RRT)는 확률적으로 complete가 항상 가능해요.

시행 횟수를 무한히 하면 path를 찾을 확률이 1에 수렴함.

근데 그게 최적경로인가? 라는 의문점이 생긴다.

66p

- Theoretical guarantees

1. 시행 횟수 무한대로 하면 무조건 경로는 찾는다는 거
2. sub-optimal (최적성 결여) : 경로 짤때마다 약간 지그재그 되어있다는 거지 그래서 거의 확정적으로 최적 경로가 아니다.
3. no easy fix : jagged bits로 지그재그로 경로가 최적화되지 않게 짜여도 다시 sampling 하지 않고서는 뭔가 경로를 바꾸기가 쉽지 않다.

67p

- A star rises

그래서 좀 더 최적화 경로에 가까워지기 위해서 RRT*, PRM* 개발함.

RRT와 PRM의 asymptotically optimal version

1. asymptotically optimal version이 뭐야? (점근적 최적성)

   solution의 cost를 sample을 무한대로 돌리면 optimal해지는 개선 방향임.

2. 어떻게? asymptotically optimal 하는데?

   rewiring : 새롭게 연결할 때 나를 거쳐서 가는 더 빠른 노드가 있나?를 계산하면서 감.

   connection radius(연결 반경) : 샘플 밀도에 따라 연결하는 범위를 수학적으로 정교하게 조절합니다.

68p

[이미지: RRT* near neighbor search 및 rewiring tree operation]
- RRT* (RRT 기존 방식과의 차별점)

1. near neighbor search

   새로운 노드 Znew를 tree에 추가할 때 parent를 봄. 위에 사진을 보면 Znew에서 일정 반경에 있는 노드 Znear을 모두 찾은 다음에, Zstart 지점에서 Znew까지 low cost가 드는 최적 경로를 찾으면서 감.

2. rewiring tree operation

   tree를 rewiring 하면서 가는건데, Znew가 tree에 들어오고, 주변 반경에 있는 Znear들한테 너 지금 부모보다 나를 연결하면 더 low cost야? 를 물어보면서 경로를 rewiring하면서 가는것임.

[https://www.youtube.com/watch?v=YKiQTJpPFkA](https://www.youtube.com/watch?v=YKiQTJpPFkA)

70p

- The many version of PRM and RRT

1. sampling 기반 planner를 최적화하기 위해 방대한 연구 자료가 있다.
2. 제일 최적해를 빨리 찾기 위해서 어느정도 이론적 보장(완전성) formal guarantees를 포기하기도 함.
3. 이런 방법들을 쓴다.

   (1) 시작지점 골지점 two trees

   (2) 이미 찾은 plan에서 타원형으로만 찾는거지. 불필요하게 사방으로 뻗지말고

   (3) domain-knowledge를 이용해 길이 있을 법한 곳에 sample을 더 많이 뿌리는거지.

   (4) computational improvements (계산 향상) 가장 계산이 많이 걸리는 충돌 체크 계산을 향상시키는거지.

71p

[이미지: RRT*와 RRT 계산량 비교]
이렇게 최적성을 보장하는 rrt*와 그냥 rrt가 계산량에 큰 차이가 없음.

이러면 무조건 rrt* 써야지

72p~

- PLANNING UNDER UNCERTAINTY (불확실성에서의 planning)

뭐. localization의 불확실성이라던가, mapping, motion 불확실성

73p

[이미지: 환경 및 로봇 움직임의 불확실성]
센서 노이즈나 예를 들어 장애물이 움직인다고 가정하면, 환경 불확실성이 존재할 수 있고, 로봇 움직임이 미끄러진다거나 오차가 있으면 이 불확실성까지 생각하면서 planning을 해야됨.

74p

- Planning under uncertainty

여태까지 우리는 알고 있는 모델(로봇, map을 전부 확실히 안다)라는 전제하에 planning을 해왔고, 환경과 모델이 주는 변수들을 execution stage(제어 단계) (내가 공부했던 더블 pid 제어) 에서 처리를 해왔다. lower-level controller나 local planner를 통해서.

그래서 우리는 이제 planning stage에서 이런 uncertainty variations 들을 고려하면서 planning 해보자는게 목표

많은 접근이 있지만, fundamental하게 사용되는

Markov Decision Process (MDP)를 사용해서 가보자.

75p

- Markov Property → Markov Process → Markov Decision Process

[이미지: Markov Property]
Markovian은 모든 상태에서 미래 상태를 현재 상태만 가지고 예상을 한다는 것임. 과거 상태를 전혀 반영하지 않고 현재로만 미래를 예측한다는 것

이 현재 상태만 고려하는 것 때문에 우리는 미래에 likelihood(발생할 수 있는 것), next state를 예측할 때  과거 데이터를 다 담아둘 필요가 없음.

76~77p

- Markov Property

[이미지: Drawing without replacement 및 복원 추출 예시]
이 페이지들에서는 Drawing without replacement (비복원 추출)과 복원 추출의 차이에 대해서 설명하고 있음.

예를 들어서 사진 같은 urn(항아리)에 파란공 2개 빨간공 1개가 있다고 치자.

근데, 비복원 추출을 해요. 한 번 뽑은 건 다시 안넣어요.

그때 2번째 뽑은 공이 파란공이었다고 치면, 3번째 (next state)를 완벽하게 정의할 수 있을까? 아님.

1번째 공(history)이 무엇이었는지 모르면, 확률은 파란공이나 빨간공 둘 중 하나니까 0.5인거지.

근데 만약에 history를 알면, 1번째 공이 빨간색이었다는 걸 알면 3번째 공을 확정지을 수 있음.

[이미지: 비복원 추출의 확률과 history]
우리는 이제 Markov Property라는게 현재 상태만 가지고 미래 상태를 추측하는건데, 이렇게 history에 따라서 결과값이 바뀌면 non Markovian 한 거지.

비복원 추출을 non Markovian 이라는 뜻입니다.

근데 반대로, 복원 추출이에요. 뽑았던 공을 다시 urn 에다가 놓고 다시 뽑으면

[이미지: 복원 추출의 확률]
현재 상태만 알고 다음 공을 예측하는 확률과 과거를 다 알고 다음 공을 예측하는 확률이 일치함.

그래서 이런걸 Markovian이라고 하는것임.

- 이게 왜 중요하냐?

로봇 제어나 자율주행 측면에서 데이터 연산량이 제일 중요한데, 다음 위치에 대한 예측 확률이 history에 영향을 받으면 너무 연산량이 많음

그래서 Markovian 한 속성을 가지는 것이 중요해서, MDP나 칼만 필터는 계산 효율성을 위해 전부다 마르코프 속성을 가진다고 가정하고 설계를 함.

78p

- Markov Process

[이미지: Markov Process의 상태 및 전이 함수]
Markovian 성질을 이용하기 위해서는 현재 상태를 좀 많이 알아야됨.

위치만 알아가지고는 Markovian 속성을 가지고 갈 수 없음.

그러니까, S: is a set of states, 뭐 위치 속도 이런 현재 상태들이고,

P는 is a state transition function 현재 상태로 미래 상태를 예측하는 function

이 두개로 다음 상태를 예측하는거지.

$X_{n+1} = X_n + z$ 는 그냥 현재 상태에서 $N(0,1)$ 정규분포 만큼 이동한다는 뜻임.

그 다음 줄은 xn 현재 상태에서 다음 xn+1로 이동할 확률 분포가 $N(x_n,1)$ 평균이 xn이고 1의 분산만큼 퍼져있다는 것임.

79p

- Markov Decision Process

[이미지: Markov Decision Process (S, A, P, R)]
자 이제는 4개의 변수로 제어하겠다. (S, A, P, R)

S : 지금 내 상태

A : 로봇의 action 나는 오른쪽으로 가겠다! , 왼쪽으로 가겠다! 등의 action

P : 전이 확률 $\Pr(s'|s,a)$ 로 이제는 현재 상태랑 action에 따라서 s’이 바뀜.

R : reward function임. 로봇이 움직였을 때 원하는 대로 이동하면 칭찬하고, 장애물에 부딪히거나 잘못된 방향으로 가면 벌을 주는 function

80p

- traditional planning

[이미지: traditional planning의 최적 경로]
우리가 원하는대로 1의 확률로 정확히 움직일 수 있다면, 여태까지 쭉 나왔던 것처럼 최적 경로 짜서 그대로 주행하면 됨. high cost(obstacles) region 만 피해서

81p

- policy

[이미지: 각 블럭에서의 policy]
하지만 우리는 확률적으로 높은 확률로 원하는대로 가지만 딴길로 셀수도 있음.

그렇기 때문에 path 보다 policy를 짬.

그러니까 내가 어디쪽으로 제어하는게 확률적으로 좋은지를 (correct action인지) 모든 블럭에서 계산해놓는거죠. reward function을 이용해서.

82p

Incorporating navigation and/or motion planning uncertainty

[이미지: 위치 불확실성 타원과 주황선 및 초록선 경로 비교]
이제는 그냥 단순 점잇기로 최적 경로를 따지는 것이 아니고, 나의 불확실성까지 고려해서 제어를 짜는 것임.

이제 타원이 로봇의 위치 불확실성인거지. 내가 어디로 길이 셀 수 있나를 확률분포적으로 타원으로 나타낸 것이야.

그래서 이 타원까지 장애물에 겹치지 않게 해서 (주황선보다는 초록선)을 선택해야 로봇이 딴길로 세더라도 obstacles에 부딪히지 않고 안전한 주행이 가능하게 할 수 있음.

이 rrt 방식을 rrbt라고 함.

Rapidly - exploring Random Belief Tree

점 + 불확실성(공분산 행렬) 을 묶어서 트리로 확장함.

내가 여기로 가면 오차가 얼마나 커질까를 예측하면서 트리를 뻗어감.
