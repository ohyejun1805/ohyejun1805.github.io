---
title: HiTPR: Hierarchical Transformer for Place Recognition in Point Cloud
short: 점군 장소 인식용 계층형 Transformer
authors: Zhixing Hou, Yan Yan, Chengzhong Xu, Hui Kong
venue: ICRA
year: 2022
field: 장소 인식
link: https://arxiv.org/abs/2204.05481
summary: LiDAR 점군을 작은 cell로 나누고 cell 안과 cell 사이에 차례로 attention을 거는 장소 인식 논문을 분석했습니다.
order: 10
---
> 점군을 작은 cell로 나눈 뒤 cell 안의 이웃 관계와 cell 사이의 전역 관계를 두 단계 Transformer로 학습해, 장소마다 descriptor 하나를 만드는 논문입니다.

## 해결하려는 문제

SLAM(위치 추정과 지도 작성을 함께 하는 기술)은 센서 잡음 때문에 시간이 갈수록 자세 추정에 drift(누적 오차)가 쌓입니다. 예전에 지나간 곳에 다시 왔다는 것을 알아보는 loop closure detection(루프 클로저 검출)이 있으면, 그 연결을 back-end 최적화에 넣어 쌓인 오차를 줄입니다.

이 논문은 LiDAR 점군 한 장을 짧은 벡터인 global descriptor(전역 기술자)로 바꾸는 문제를 다룹니다. 지도에 저장해 둔 descriptor 가운데 지금 스캔과 가장 가까운 것을 찾으면, 그곳이 다시 온 장소의 후보가 됩니다. 저자들은 카메라 방식이 조명, 시야각, 바라보는 방향에 크게 흔들리는 반면 LiDAR는 360도를 보고 조명 영향을 덜 받는다는 점에서 출발합니다.

## 기존 방식의 한계

서론에서 짚은 한계는 네 가지입니다.

- PointNetVLAD와 PCAN은 점군을 순서 없는 독립된 점의 모음으로 다뤄, 가까운 점들이 이루는 지역 구조를 놓칩니다.
- SOE-Net은 점 주변을 여러 방향의 convolution으로 묶지만, 학습이 끝나면 kernel이 고정돼 장면이 달라도 같은 방식으로만 반응합니다.
- LPD-Net은 곡률 변화 같은 수작업 특징 10종을 미리 계산해 넣고, NDT-Transformer는 점군을 격자로 나눠 NDT(정규분포 변환)로 바꿔 두어야 합니다. 저자들은 이런 전처리가 SLAM의 실시간 루프 클로저에 맞지 않는다고 봅니다.
- 전역 정보를 모으는 데 흔히 쓰는 NetVLAD 층은 메모리를 많이 쓰고 비효율적입니다.

## 핵심 아이디어

HiTPR은 point cell 생성, short-range transformer(SRT), long-range transformer(LRT), descriptor 집계의 네 단계로 이루어집니다. 저자들의 비유로는 SRT에서 점 하나가 단어이고 그 이웃이 문장이며, LRT에서는 점군 전체가 문장이고 cell 하나가 단어입니다.

### Point cell 생성

입력은 지면을 지우고 평균을 0으로 옮긴 뒤 [-1, 1] 범위로 줄인 점 4096개입니다. FPS(farthest point sampling, 이미 고른 점에서 가장 먼 점을 차례로 고르는 샘플링)로 중심점을 뽑고, 원래 점군에서 중심점마다 가까운 이웃 K개를 찾아 점 K+1개짜리 cell을 만듭니다. 샘플링 비율이 작을수록 cell이 많아지고, 이웃 수가 샘플링 비율보다 크면 cell끼리 겹칩니다. 최종 설정은 샘플링 비율 4, 이웃 32개입니다.

### SRT: cell 안의 지역 특징

중심점의 embedding에서 Query를, 이웃 점의 embedding에서 Key와 Value를 만듭니다. Query와 Key의 내적 대신 뺄셈으로 관계를 구하는 vector attention(특징 채널마다 가중치가 따로 붙는 attention)을 쓰고, 상대 위치를 부호화한 값을 attention과 Value 양쪽에 더합니다.

$$
S_n = \sum_{k=1}^{K} \mathrm{Softmax}\Big(\mathrm{LN}\big(\mathrm{MLP}(Q_S - K_S + \delta)\big)\Big) \odot \left(V_S + \delta\right), \qquad \delta = \gamma(P_n - P_{nk})
$$

- $P_n$, $P_{nk}$: cell의 중심점과 k번째 이웃 점의 좌표
- $\gamma$: 상대 위치를 부호화하는 MLP
- LN, $\odot$: Layer Normalization과 원소별 곱

결과는 cell마다 64차원 지역 특징 하나입니다.

### LRT: cell 사이의 전역 관계

SRT가 낸 cell 특징을 MLP와 세 선형 변환에 통과시켜 Query, Key, Value를 만들고, 일반적인 scaled dot-product attention을 계산합니다.

$$
\mathrm{Attn} = \mathrm{Softmax}\left(\frac{Q_L K_L^{\top}}{\sqrt{D_k}}\right) V_L, \qquad F_L^{m} = \mathrm{Act}\big(\mathrm{BatchNorm}(\mathrm{Lin}(\mathrm{Attn}))\big) + F_L^{m-1}
$$

이 block을 residual 연결로 4개 쌓고, 각 block의 256차원 출력을 이어 붙여 1024차원 특징을 만듭니다. attention을 점이 아니라 cell 단위로 계산하므로 다루는 token 수가 원래 점 수보다 훨씬 적습니다.

### Descriptor 집계와 학습

NetVLAD 대신 선형 변환, batch normalization, 활성화 함수를 거친 특징을 모든 cell에 대해 max pooling해 1024차원 global descriptor 하나를 만듭니다. 전역 문맥은 LRT가 이미 담았으니 단순한 pooling으로 충분하다는 판단입니다. 학습에는 PointNetVLAD의 lazy quadruplet loss를 쓰고, 중심 사이 거리가 10 m 이하이면 같은 장소(positive), 50 m를 넘으면 다른 장소(negative)로 봅니다.

## 결과

Oxford RobotCar의 submap 21,711개로 학습하고 3,030개로 시험했습니다. 대학(U.S.), 주거 지역(R.A.), 업무 지구(B.D.)를 담은 in-house 데이터셋 세 개는 학습 없이 시험에만 썼습니다. 지표는 상위 1%와 상위 1개 후보 안에 정답이 들어온 비율(average recall @1%, @1)이며, 아래 값은 논문 Table I에서 옮겼습니다.

| 방법 | Oxford @1% | Oxford @1 | U.S. @1 | R.A. @1 | B.D. @1 |
| --- | --- | --- | --- | --- | --- |
| PointNetVLAD | 80.33 | 62.76 | 65.96 | 55.31 | 58.87 |
| PCAN | 83.81 | 69.05 | 62.50 | 57.00 | 58.14 |
| LPD-Net, 수작업 특징 제외 | 91.61 | 82.41 | 77.25 | 65.66 | 69.51 |
| SOE-Net, 같은 loss로 재학습 | 93.41 | 84.20 | - | - | - |
| HiTPR | 93.71 | 86.63 | 80.86 | 78.16 | 74.26 |
| LPD-Net, 수작업 특징 포함 | 94.20 | 85.57 | 84.02 | 81.18 | 81.19 |

- 수작업 특징 없이도 Oxford @1에서는 원래 LPD-Net(85.57)보다 높았습니다. 하지만 in-house 세 곳에서는 수작업 특징을 쓴 LPD-Net이 @1%와 @1 모두 앞서므로, **LPD-Net을 넘었다는 주장은 Oxford @1에 한정해 읽어야 합니다.**
- 파라미터는 2.72M으로 PointNetVLAD(19.78M)보다 훨씬 적고, Tesla P40에서 프레임당 36.2 ms(PointNetVLAD 37.8 ms, LPD-Net 49.3 ms)였습니다(Table III). 다만 같은 표의 FLOPs는 308로 PointNetVLAD(214)보다 큽니다.
- 샘플링 비율을 8까지 키워도 Oxford @1%가 92% 이상으로 유지됐고, 16과 32에서는 91.10, 88.70으로 떨어졌습니다(Table II). descriptor는 차원이 클수록 좋았는데, 저자들도 LPD-Net은 256차원으로 @1% 94.92를 낸다고 적었습니다.
- SRT나 LRT를 하나씩 뺀 비교는 없어서 두 단계가 각각 얼마나 기여하는지는 표로 확인되지 않습니다.

## 내가 쓸 수 있는 부분

ALM 4륜 독립조향 프로젝트에서 3D 지도 위의 초기 위치를 찾으려고 Scan Context를 다뤘습니다. 제가 다룬 구현은 반경 10 m를 링 20개(0.5 m 간격)와 부채꼴 60개(6도 간격)로 나누고, 칸마다 가장 높은 점의 높이를 적은 20×60 행렬을 descriptor로 씁니다. HiTPR 논문도 관련 연구에서 Scan Context를 주변 물체의 높이를 BEV로 펼쳐 담는 수작업 descriptor로 분류합니다.

| 비교 | Scan Context | HiTPR |
| --- | --- | --- |
| descriptor | 링과 부채꼴 칸별 최대 높이 | 학습한 1024차원 벡터 |
| 학습 데이터 | 필요 없음 | 필요함(Oxford로 학습) |
| 회전 | 열을 밀며 비교해 yaw까지 추정 | 본문에 회전 실험 없음 |
| 출력 | 후보 장소와 yaw | 후보 장소 |

- 두 방법 모두 결과는 후보입니다. 제가 다룬 파이프라인도 Scan Context가 고른 후보 위치를 초기값으로 ICP(점군 정합)를 돌려 최종 위치를 맞추는 구조였습니다. HiTPR은 상대 자세를 추정하지 않으므로, 같은 자리에 들어가는 후보 생성기로 바꿔 끼워 볼 수 있습니다.
- 지역 특징을 먼저 만들고 그 위에서 전역 관계를 보는 2단 구조와, NetVLAD 대신 max pooling을 써서 파라미터를 줄인 선택은 다른 점군 네트워크를 설계할 때도 참고할 만합니다.
- 논문의 평가는 같은 방식으로 만든 submap끼리의 비교입니다. Scan Context 튜닝 계획을 세울 때 가장 먼저 꼽은 변수는 지도가 돌아다니며 본 점의 합집합이라 실제 스캔에서는 보이지 않는 벽 너머 점까지 DB에 들어간다는 점이었습니다. 학습 기반 descriptor로 바꿔도 이 차이는 그대로 남을 가능성이 큽니다.

## 내가 구현한다면

논문 본문에 코드 링크가 없어서, 작은 규모로 직접 구현해 확인할 계획입니다.

1. SRT와 LRT를 PyTorch로 짜서 PointNetVLAD benchmark의 Oxford 데이터로 학습하고, LRT를 빼고 cell 특징을 바로 max pooling하는 모델과 비교하겠습니다. 논문에 없는 LRT의 기여를 숫자로 보려는 실험입니다.
2. 시험 submap을 yaw 방향으로 30도씩 돌려 질의로 넣고 recall@1 변화를 재겠습니다. 같은 질의에 Scan Context도 돌려, 열 이동으로 회전을 흡수하는 방식과 비교합니다.
3. ALM 실내 지도에서 MID-360 스캔을 10프레임씩 누적해 4096점 submap을 만들고, 정답 위치 기준으로 두 방법의 정답 후보 순위를 비교하겠습니다. 성공률 대신 순위를 쓰는 것은 연속값이라 적은 반복으로도 차이가 보이기 때문이며, Scan Context 튜닝 때 정한 기준을 그대로 따릅니다.
