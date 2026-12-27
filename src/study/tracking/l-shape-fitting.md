---
title: L-shape fitting으로 상자와 방향 구하기
summary: 군집 점들을 1도씩 돌려 가며 넓이가 가장 작은 상자를 찾아, 물체의 중심과 크기, 방향(yaw)을 구하는 코드를 정리했습니다.
kind: 알고리즘
source: 자율주행 동아리
project_id: gigacha
group:
order: 20
keywords: L-shape fitting, 경계 상자, yaw 추정, PCL
---
L-shape fitting은 LiDAR 군집에 방향이 있는 직사각형 상자(oriented bounding box)를 맞추는 방법입니다. LiDAR는 차의 보이는 면만 찍기 때문에, 비스듬한 각도에서 보면 점들이 두 변이 직각으로 만나는 L자 모양으로 찍힙니다. 이 L자에 가장 잘 맞는 상자를 찾으면 물체의 중심과 크기뿐 아니라 놓인 방향(yaw)까지 얻습니다.

## 핵심 아이디어

좌표축에 맞춘 상자(AABB, axis-aligned bounding box)는 점들의 x, y 최솟값과 최댓값만으로 바로 구할 수 있습니다. 하지만 차가 비스듬히 서 있으면 실제보다 크게 잡히고 방향 정보도 없습니다. 그래서 상자 방향의 후보 θ를 여러 개 놓고, 방향마다 점들을 감싸는 상자의 넓이를 비교해 가장 작은 것을 고릅니다.

방향 θ의 두 축을 단위벡터 $\mathbf{e}_1 = (\cos\theta, \sin\theta)$, $\mathbf{e}_2 = (-\sin\theta, \cos\theta)$ 로 둡니다. 점 $\mathbf{p}_i$ 를 두 축에 투영한 좌표를 $c_{1,i} = \mathbf{p}_i \cdot \mathbf{e}_1$, $c_{2,i} = \mathbf{p}_i \cdot \mathbf{e}_2$ 라고 하면, 이 방향의 상자 넓이와 고르는 방향은 다음과 같습니다.

$$
A(\theta) = \Big(\max_i c_{1,i} - \min_i c_{1,i}\Big)\Big(\max_i c_{2,i} - \min_i c_{2,i}\Big), \qquad \theta^* = \operatorname*{arg\,min}_{\theta} A(\theta)
$$

> 상자를 90가지 방향으로 대 보고, 점을 가장 빠듯하게 감싸는 방향을 물체의 방향으로 봅니다.

직사각형은 90도 돌리면 가로와 세로만 바뀐 같은 상자가 되므로, 0도 이상 90도 미만만 보면 모든 방향을 본 셈입니다. 코드는 1도 간격으로 90개 후보를 확인하므로 방향 해상도는 1도입니다.

## 동작 순서

1. **높이 정하기**: 군집 전체의 z 최솟값과 최댓값으로 상자의 높이(`hgt`)와 높이 방향 중심(`z`)을 정합니다.
2. **윤곽 점 고르기**: 군집 바닥에서 0.3 m 넘게 높은 점만 골라 x, y 평면에 내립니다. 바닥 근처에 섞인 점이 윤곽을 넓히지 않게 하는 처리이고, 남은 점이 3개보다 적으면 모든 점을 씁니다.
3. **방향 탐색**: θ를 0도부터 89도까지 1도씩 바꾸며 점들을 두 축에 투영하고, 최솟값과 최댓값으로 상자 넓이를 계산합니다. 넓이가 가장 작은 θ와 그때의 경계를 기억합니다.
4. **중심 되돌리기**: 돌린 좌표계에서 구한 상자 중심 $(\bar c_1, \bar c_2)$ 를 원래 좌표계로 돌려 $(x, y) = \bar c_1 \mathbf{e}_1 + \bar c_2 \mathbf{e}_2$ 를 얻습니다.
5. **길이와 방향 정리**: 두 변 중 긴 쪽을 길이(`len`), 짧은 쪽을 폭(`wid`)으로 둡니다. 긴 변이 두 번째 축 방향이면 θ에 90도를 더해, yaw가 항상 긴 변 방향을 가리키게 합니다.

## 코드에서 보기

동아리 LiDAR 군집화 코드의 `fitLShape` 함수에서 윤곽 점 고르기, 방향 탐색, 결과 정리 부분을 옮겼습니다.

```cpp
// 바닥에서 0.3 m 넘게 높은 점만 x, y 평면에 내려 윤곽 계산에 사용
float cut_height_threshold = min_pt.z + 0.3f;
for (const auto& p : cluster->points)
    if (p.z > cut_height_threshold)
        points_2d.push_back(Eigen::Vector2f(p.x, p.y));
// (남은 점이 3개 미만이면 모든 점을 다시 담음)

for (int angle_step = 0; angle_step < 90; angle_step++)   // 0~89도, 1도 간격
{
    float theta = angle_step * (M_PI / 180.0f);
    float cos_t = std::cos(theta);
    float sin_t = std::sin(theta);
    // current_min_x ~ current_max_y 초기화 생략
    for (const auto& p : points_2d)
    {
        float rx =  p.x() * cos_t + p.y() * sin_t;    // e1 축 좌표
        float ry = -p.x() * sin_t + p.y() * cos_t;    // e2 축 좌표
        if (rx < current_min_x) current_min_x = rx;
        if (rx > current_max_x) current_max_x = rx;
        if (ry < current_min_y) current_min_y = ry;
        if (ry > current_max_y) current_max_y = ry;
    }
    float area = (current_max_x - current_min_x) * (current_max_y - current_min_y);
    if (area < min_area) { min_area = area; best_angle = theta; /* 경계도 함께 저장 */ }
}

// 돌린 좌표계의 상자 중심을 원래 좌표계로 되돌림
float cx_rot = (best_min_x + best_max_x) / 2.0f;
float cy_rot = (best_min_y + best_max_y) / 2.0f;
float cos_best = std::cos(best_angle);
float sin_best = std::sin(best_angle);
box.x = cx_rot * cos_best - cy_rot * sin_best;
box.y = cx_rot * sin_best + cy_rot * cos_best;

// 긴 변을 길이로 두고 yaw도 긴 변 방향으로 맞춤
float dim_x = best_max_x - best_min_x;
float dim_y = best_max_y - best_min_y;
if (dim_x < dim_y) { std::swap(dim_x, dim_y); best_angle += (M_PI / 2.0f); }
box.len = dim_x;  box.wid = dim_y;  box.yaw = best_angle;
```

## 적용한 곳

`fitLShape`는 군집 하나를 받아 `BoxInfo`(중심 x, y, z와 길이, 폭, 높이, yaw)를 돌려줍니다. 동아리 코드에서 군집마다 상자를 만드는 단계를 맡고, 이 함수로 얻으려던 것은 차가 얼마나 틀어져 있는지, 즉 heading입니다. 추적 노드는 detection 상자의 중심과 방향을 측정값으로 받으므로, 여기서 구한 yaw가 EKF의 yaw 측정으로 이어집니다.

## 한계와 개선 방향

- **앞뒤 구분 없음**: 상자만으로는 차의 앞과 뒤를 가릴 수 없어 yaw가 0도 이상 180도 미만으로만 나옵니다. 실제 진행 방향과 180도 어긋날 수 있으므로, 추적에 쓸 때는 예측 yaw와의 차이가 90도를 넘으면 측정 yaw를 180도 돌려 맞추는 처리가 필요합니다.
- **한 면만 보일 때**: 점이 차의 한 면에만 찍혀 I자 모양이 되면 넓이 기준으로는 크기와 방향이 불안정합니다. 넓이 대신 점이 상자 변에 얼마나 붙어 있는지를 보는 기준(closeness, variance)도 제안되어 있습니다(Zhang 외, 2017, IEEE IV).

## 정리

| 항목 | 내용 |
|---|---|
| 입력과 출력 | 군집 점들 → 중심, 길이, 폭, 높이, yaw |
| 방향 찾기 | 0~89도를 1도씩 돌려 넓이가 가장 작은 상자 선택 |
| 점 고르기 | 바닥에서 0.3 m 넘게 높은 점만 윤곽 계산에 사용 |
| yaw 정리 | 긴 변 방향으로 맞춤, 앞뒤 180도 모호성은 남음 |
