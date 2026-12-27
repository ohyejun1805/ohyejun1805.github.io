---
title: Hungarian 알고리즘으로 짝 정하기
summary: track과 detection 사이의 거리로 비용 행렬을 만들고, 비용 합이 가장 작은 짝을 찾는 Hungarian 알고리즘의 원리와 추적 코드의 연관 함수를 정리했습니다.
kind: 알고리즘
source: 자율주행 동아리
project_id: gigacha
group:
order: 40
keywords: Hungarian 알고리즘, Munkres, 비용 행렬, 데이터 연관
---
추적에서는 매 프레임 "이번에 찾은 상자(detection)가 어느 물체(track)의 다음 모습인가"를 정해야 합니다. 가장 가까운 것끼리 하나씩 짝지으면, 앞에서 고른 짝 때문에 뒤의 물체가 엉뚱한 상자를 받는 일이 생깁니다. Hungarian 알고리즘은 모든 짝의 비용 합이 가장 작아지는 조합을 한 번에 찾습니다.

## 비용 행렬

행은 track, 열은 detection입니다. 칸에는 둘 사이의 거리를 넣고, 멀수록 비용이 큽니다.

| | det 0 | det 1 | det 2 |
|---|---|---|---|
| track 0 | 1.2 | 4.0 | 6.5 |
| track 1 | 3.8 | 0.9 | 5.1 |
| track 2 | 7.0 | 2.2 | 1.5 |

위 예시라면 (track 0, det 0), (track 1, det 1), (track 2, det 2)를 고를 때 합이 1.2 + 0.9 + 1.5 = 3.6으로 가장 작습니다. 칸이 많아지면 모든 조합을 따져 볼 수 없으므로, 다항 시간에 최적해를 주는 Hungarian 알고리즘을 씁니다.

## 알고리즘의 흐름

Munkres가 정리한 방식은 행렬에서 0을 만들어 가며 짝을 찾습니다.

1. **행 빼기.** 각 행에서 그 행의 최솟값을 뺍니다. 모든 행에 0이 최소 하나 생깁니다.
2. **열 빼기.** 각 열에서도 최솟값을 뺍니다.
3. **0 덮기.** 모든 0을 가장 적은 수의 가로줄과 세로줄로 덮습니다. 줄 수가 행렬 크기와 같으면 0 위에서 겹치지 않는 짝을 고를 수 있으므로 끝납니다.
4. **조정.** 줄이 모자라면, 덮이지 않은 칸 중 최솟값을 덮이지 않은 칸에서 빼고 두 줄이 겹친 칸에는 더한 뒤 3단계로 돌아갑니다.

한 행에 0이 여러 개라 어느 짝을 골라야 할지 애매한 경우가 있는데, 3단계의 줄 덮기가 이를 정리해 줍니다.

> 비용을 빼도 최적의 짝은 바뀌지 않습니다. 한 행 전체에서 같은 값을 빼면, 그 행에서 무엇을 고르든 합이 똑같이 줄어들기 때문입니다.

## 추적 코드에서 쓰는 방법

### 비용 행렬 만들기

```cpp
for (size_t i = 0; i < tracks_.size(); i++) {
  geometry_msgs::Point predicted_pos = tracks_[i].kf.getPosition();
  Eigen::MatrixXd covariance = tracks_[i].kf.getCovariance();
  for (size_t j = 0; j < detections.detections.size(); j++) {
    geometry_msgs::Point det_center = getCenter(detections.detections[j]);
    double mahal_dist = calculateMahalanobisDistance(predicted_pos, det_center, covariance);
    if (mahal_dist > gating_threshold_) cost_matrix[i][j] = 1e6;  // 게이트 밖: 사실상 금지
    else cost_matrix[i][j] = mahal_dist;
  }
}
```

거리는 단순 유클리드 거리가 아니라 EKF가 예측한 위치와 공분산으로 계산한 [Mahalanobis 거리](../mahalanobis/)입니다. 게이트를 벗어난 칸은 1e6을 넣어, 알고리즘이 고르지 않게 만듭니다.

### `HungarianAlgorithm::solve`

- track이나 detection 중 하나라도 비어 있으면 바로 돌려줍니다.
- 두 수가 다르면 큰 쪽에 맞춰 정사각 행렬로 늘리고, 남는 칸은 dummy로 채웁니다.
- Munkres로 짝을 구한 뒤 dummy와 맺어진 짝은 빼고, 짝이 없는 track은 -1로 남깁니다.

### 짝 확정: `associateDetectionsToTracks`

```cpp
matched_tracks = HungarianAlgorithm::solve(cost_matrix);
for (size_t i = 0; i < matched_tracks.size(); i++) {
  int j = matched_tracks[i];
  if (j >= 0 && j < (int)detections.detections.size()) {
    if (cost_matrix[i][j] > max_mahalanobis_distance_) matched_tracks[i] = -1;  // 억지 짝 취소
    else det_matched[j] = true;
  }
}
```

| 상황 | 처리 |
|---|---|
| track이 하나도 없음 | 모든 detection을 미매칭으로 보내 새 track 후보로 |
| detection이 하나도 없음 | 모든 track을 -1(이번 프레임 미매칭)로 |
| 짝은 지어졌지만 거리가 너무 큼 | 합을 줄이려 억지로 묶인 짝으로 보고 취소 |
| 끝까지 짝이 없는 detection | 미매칭 목록에 넣어 새 track으로 |

Hungarian 알고리즘은 항상 누군가와 짝을 지어 주기 때문에, 마지막의 거리 검사가 꼭 필요합니다. 짝이 확정된 track은 [EKF](../ekf-ctrv/)로 갱신합니다.
