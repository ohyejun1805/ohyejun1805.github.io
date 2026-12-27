---
title: Mahalanobis 거리와 게이팅
summary: 방향마다 다른 불확실성을 반영해 거리를 재는 Mahalanobis 거리의 원리와, 추적 코드에서 게이팅과 짝짓기 비용으로 쓴 방법을 정리했습니다.
kind: 개념
source: 자율주행 동아리
project_id: gigacha
group:
order: 30
keywords: Mahalanobis 거리, 공분산, 게이팅, 데이터 연관
---
Mahalanobis distance(마할라노비스 거리)는 두 점의 차이를 그 방향의 불확실성으로 나눠 재는 거리입니다. 추적에서는 칼만 필터가 예측한 위치와 새로 들어온 측정이 같은 물체로 볼 만큼 가까운지 판단할 때 씁니다. 예측의 불확실성은 방향마다 다르기 때문에, 자로 잰 거리(유클리드 거리)만으로 판단하면 엉뚱한 짝을 고르기 쉽습니다.

## 핵심 아이디어

1차원에서는 차이를 표준편차로 나눈 값, 즉 표준편차 몇 개만큼 떨어져 있는지를 봅니다.

$$
d = \frac{\lvert x - \mu \rvert}{\sigma}
$$

여러 차원에서는 차이 벡터 $\mathbf{y}$ 와 공분산 행렬 $S$ 로 씁니다. $\mathbf{z}$ 는 측정, $\hat{\mathbf{z}}$ 는 예측입니다.

$$
d_M = \sqrt{\mathbf{y}^\top S^{-1} \mathbf{y}}, \qquad \mathbf{y} = \mathbf{z} - \hat{\mathbf{z}}
$$

$S$ 가 대각행렬이면 축마다 차이를 그 축의 표준편차로 나눈 뒤 유클리드 거리를 재는 것과 같습니다.

$$
d_M = \sqrt{\left(\frac{\Delta x}{\sigma_x}\right)^2 + \left(\frac{\Delta y}{\sigma_y}\right)^2 + \left(\frac{\Delta z}{\sigma_z}\right)^2}
$$

> 같은 1 m라도 불확실성이 큰 방향에서는 가깝고, 작은 방향에서는 멉니다.

$S^{-1}$ 을 곱하는 부분이 방향별 가중치입니다. 공분산이 큰(불확실한) 방향은 역행렬에서 작은 값이 되어 거리를 작게 계산하고, 공분산이 작은(확실한) 방향은 큰 값이 되어 거리를 크게 계산합니다.

그래서 거리가 같은 점들을 이으면 원이 아니라 타원(3차원에서는 타원체)이 됩니다. 타원의 축은 $S$ 의 고유벡터 방향이고, 축 길이는 고유값의 제곱근에 비례합니다. $S$ 가 단위행렬이면 유클리드 거리와 같아집니다.

## 예시로 비교하기

어떤 track의 예측 위치를 기준으로, 진행 방향의 표준편차가 1.5 m, 옆 방향의 표준편차가 0.3 m라고 하겠습니다. 진행 방향으로는 속력을 조금만 잘못 추정해도 위치가 앞뒤로 어긋나므로 불확실성이 큽니다. 이때 detection 두 개가 들어왔습니다.

| detection | 진행 방향 차이 | 옆 방향 차이 | 유클리드 거리 | Mahalanobis 거리 |
|---|---|---|---|---|
| A | 1.2 m | 0 m | 1.2 m | 1.2 / 1.5 = 0.8 |
| B | 0 m | 0.6 m | 0.6 m | 0.6 / 0.3 = 2.0 |

유클리드 거리로는 B가 두 배 가깝습니다. 하지만 B는 불확실성이 작은 옆 방향으로 표준편차의 2배를 벗어났으니 옆 차선의 다른 물체일 가능성이 큽니다. A는 원래 많이 흔들리는 진행 방향으로 0.8 표준편차만 벗어났으므로 같은 물체일 가능성이 더 높습니다.

## 게이팅과 짝짓기에서 쓰는 법

동아리 추적 코드는 Mahalanobis 거리를 두 군데에서 씁니다.

1. **게이팅(gating)**: 예측 위치에서 너무 먼 detection은 짝 후보에서 뺍니다. 거리가 `gating_threshold_`를 넘으면 비용을 1e6으로 둡니다.
2. **짝짓기 비용**: 문턱 안에 든 쌍은 거리를 그대로 비용 행렬에 넣습니다. 이 행렬을 Hungarian 알고리즘에 넘겨 짝을 정하고, 정해진 짝도 거리가 `max_mahalanobis_distance_`보다 크면 취소합니다.

문턱값은 흔히 카이제곱 분포로 정합니다. 예측이 맞고 오차가 가우시안이면 $d_M^2$ 은 측정 차원 수를 자유도로 하는 카이제곱 분포를 따릅니다. 위치 3차원이라면 올바른 측정의 99%가 $d_M^2 \le 11.34$, 즉 $d_M \le 3.37$ 안에 들어옵니다.

## 코드에서 보기

동아리 추적 노드(`GigachaLidarTracking`)의 거리 계산 함수와, 비용 행렬을 채우는 부분입니다.

```cpp
double calculateMahalanobisDistance(const geometry_msgs::Point& predicted,
                                    const geometry_msgs::Point& measurement,
                                    const Eigen::MatrixXd& covariance)
{
    Eigen::Vector3d pred(predicted.x, predicted.y, predicted.z);
    Eigen::Vector3d meas(measurement.x, measurement.y, measurement.z);
    Eigen::Vector3d diff = meas - pred;                 // 측정 - 예측

    // 6x6 상태 공분산에서 위치(3x3) 부분만 사용
    Eigen::Matrix3d S = covariance.block<3, 3>(0, 0);
    if (S.determinant() < 1e-6) return 100.0;           // 역행렬이 불안정하면 먼 것으로 처리

    Eigen::Matrix3d S_inv = S.inverse();
    return std::sqrt(diff.transpose() * S_inv * diff);
}

// buildCostMatrix 안: track i(예측 위치, 공분산)와 detection j(상자 중심)
double mahal_dist = calculateMahalanobisDistance(predicted_pos, det_center, covariance);
if (mahal_dist > gating_threshold_) cost_matrix[i][j] = 1e6;   // 게이트 밖
else cost_matrix[i][j] = mahal_dist;
```

공분산은 EKF의 `getCovariance()`로 꺼낸 예측 공분산입니다. 행렬식이 거의 0이면 역행렬 계산이 불안정하므로, 그때는 큰 값(100.0)을 돌려 먼 것으로 처리합니다.

## 더 다듬을 점

칼만 필터에서 정석적인 게이팅은 예측 공분산에 측정 잡음까지 더한 innovation covariance(혁신 공분산) $S = H P^- H^\top + R$ 을 씁니다. 이 코드는 상태 공분산의 위치 블록만 쓰므로 측정 잡음 $R$ 이 빠져 있습니다. 측정 행렬 $H$ 가 위치 성분을 그대로 꺼내는 구조라, 위치 블록에 $R$ 의 위치 부분(대각 0.1)을 더하면 정석과 같아집니다. 지금 방식은 공분산을 작게 잡는 셈이어서 거리가 크게 나오고, 게이트가 의도보다 엄격하게 동작합니다.

## 정리

| 항목 | 내용 |
|---|---|
| 정의 | 차이를 방향별 불확실성으로 나눈 거리, $\sqrt{\mathbf{y}^\top S^{-1}\mathbf{y}}$ |
| 유클리드 거리와 차이 | 같은 거리의 경계가 원이 아니라 공분산 모양의 타원 |
| 추적에서 쓰는 곳 | 게이팅, Hungarian 알고리즘의 비용 |
| 코드의 공분산 | EKF 상태 공분산의 위치 3x3 블록 |
| 문턱 정하기 | 카이제곱 분포 (위치 3차원, 99%: $d_M \le 3.37$) |
