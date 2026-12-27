---
title: LiDAR 객체 추적 전체 흐름
summary: 점군을 물체 단위로 묶고 상자를 맞춘 뒤, 이전 프레임의 track과 짝지어 EKF로 갱신하는 추적 흐름을 한눈에 정리했습니다.
kind: 구현 기록
source: 자율주행 동아리
project_id: gigacha
group:
order: 5
keywords: LiDAR, 다중 객체 추적, 데이터 연관, MORAI
---
자율주행차가 주변 차를 피하거나 따라가려면 물체가 지금 어디 있는지뿐 아니라 어느 방향으로 얼마나 빨리 움직이는지 알아야 합니다. LiDAR는 매 프레임 점의 집합만 주므로, 점을 물체 단위로 묶고 프레임 사이에서 같은 물체를 이어 붙여야 속도와 방향을 구할 수 있습니다. 자율주행 동아리 기가차(THE GIGACHA)에서 MORAI 시뮬레이터의 LiDAR 데이터로 이 과정을 공부하고 추적 코드에 적용했습니다.

> 한 프레임 안에서는 어떤 점들이 한 물체인지를, 프레임 사이에서는 이 물체가 아까 본 그 물체인지를 풉니다.

## 전체 흐름

추적은 네 단계로 나뉩니다. 앞의 두 단계는 한 프레임 안에서 물체를 찾고, 뒤의 두 단계는 프레임 사이에서 같은 물체를 이어 상태를 추정합니다. 이 주제의 노트들도 이 순서대로 이어집니다.

| 단계 | 하는 일 | 쓰는 방법 | 관련 노트 |
|---|---|---|---|
| 군집화 | 가까운 점끼리 묶어 물체 후보를 만듭니다 | KD-tree로 이웃 점 탐색 | KD-tree와 이웃 점 탐색 |
| 상자 맞추기 | 군집마다 중심, 크기, 방향(yaw)을 구합니다 | L-shape fitting | L-shape fitting으로 상자와 방향 구하기 |
| 데이터 연관 | 기존 track과 새 detection의 짝을 정합니다 | Mahalanobis 거리, Hungarian 알고리즘 | Mahalanobis 거리와 게이팅, Hungarian 알고리즘으로 짝 정하기 |
| 상태 추정 | 짝이 정해진 track의 위치, 속도, 방향을 갱신합니다 | EKF, CTRV 모델 | EKF와 CTRV 모델로 객체 추적 |

여기서 track은 여러 프레임에 걸쳐 따라가고 있는 물체 하나의 기록이고, detection은 이번 프레임에서 새로 찾은 물체 상자입니다. 데이터 연관은 결국 어느 detection이 어느 track의 다음 모습인지 정하는 문제입니다.

## 한 프레임의 처리 순서

동아리 코드는 군집화 코드와 추적 노드가 나뉘어 있습니다. 추적 노드(ROS 1, C++)는 상자 목록을 `vision_msgs/Detection3DArray` 메시지로 받아 아래 순서로 처리합니다.

1. **측정값 꺼내기**: detection마다 상자 중심(`getCenter`)과, 상자 방향 quaternion에서 뽑은 yaw(`getYawFromQuaternion`)를 측정값으로 씁니다.
2. **예측**: 모든 track의 EKF를 지난 처리 이후 흐른 시간 dt만큼 앞으로 굴려, 이번 프레임에 있을 위치와 그 불확실성(공분산)을 구합니다.
3. **비용 행렬**: track(행)과 detection(열)의 모든 쌍에 대해 예측 위치와 detection 중심 사이의 Mahalanobis 거리를 계산합니다. 문턱(`gating_threshold_`)을 넘는 쌍은 비용을 1e6으로 둬 사실상 후보에서 뺍니다.
4. **할당**: Hungarian 알고리즘으로 비용 합이 가장 작은 짝을 고르고, 고른 짝이라도 거리가 `max_mahalanobis_distance_`보다 크면 취소합니다.
5. **갱신**: 짝이 정해진 track은 detection의 중심과 yaw로 EKF를 갱신합니다.
6. **track 관리**: 짝이 없는 detection은 새 track의 후보가 되고, 짝을 찾지 못한 track은 놓친 프레임 수(`disappeared_count`)가 쌓입니다. 놓쳐도 되는 프레임 수의 상한은 `max_disappeared_frames_`로 둡니다.
7. **출력**: 추적 결과와 RViz 표시용 marker를 발행합니다.

예측, 연관, 갱신이 매 프레임 한 묶음으로 돕니다. 연관 단계가 EKF의 예측 위치와 공분산을 그대로 쓰기 때문에, 예측이 좋아야 짝도 잘 맞습니다.

## 단계 사이를 오가는 데이터

| 단계 | 입력 | 출력 |
|---|---|---|
| 군집화 | 한 프레임의 점군 | 물체별 점 묶음(cluster) |
| 상자 맞추기 | cluster 하나 | 중심 x, y, z와 길이, 폭, 높이, yaw (`BoxInfo`) |
| 데이터 연관 | 예측된 track 목록, detection 목록 | track별 짝 detection 번호(없으면 -1), 짝 없는 detection 목록 |
| 상태 추정 | 짝이 된 detection의 중심과 yaw | 위치, 속력, yaw, yaw rate 추정값과 공분산 |

## 코드에서 보기

동아리 추적 노드(`GigachaLidarTracking`)에서 track 하나가 들고 있는 정보입니다. 원래 추적 코드에서 track마다 들고 있던 필터를 EKF로 바꿨습니다.

```cpp
struct Track
{
    int track_id;                        // track 고유 번호
    ExtendedKalmanFilter kf;             // 상태 추정기 (기존 필터를 EKF로 교체)
    vision_msgs::Detection3D detection;  // 마지막으로 짝지은 detection
    int disappeared_count;               // 연속으로 짝을 못 찾은 프레임 수
    ros::Time last_seen;                 // 마지막으로 관측된 시각
    int age;                             // track의 나이
};
```

## 적용한 곳

- 원래 추적 코드의 필터를 확장 칼만 필터로 바꾸고, 움직이는 물체와 정지 물체를 나눠 추적했습니다. 정지 물체는 속력과 yaw rate를 0으로 맞춥니다.
- 같은 수정에서 내 차 속도를 받는 odometry 구독(`odom_sub_`)과 `my_car_velocity_` 변수를 추가했습니다.
- Hungarian 부분은 0이 여러 개 겹칠 때 어느 짝을 골라야 할지 정하지 못하는 간이 구현이라는 점을 확인하고, 다음 개선 과제로 남겼습니다.

## 정리

- 추적은 군집화, 상자 맞추기, 데이터 연관, 상태 추정의 네 단계로 이어집니다.
- 앞의 두 단계는 한 프레임 안의 일이고, 뒤의 두 단계는 프레임 사이를 잇는 일입니다.
- 데이터 연관은 EKF가 예측한 위치와 공분산으로 Mahalanobis 거리를 재고, Hungarian 알고리즘으로 짝을 정합니다.
- 동아리 코드에서는 track마다 EKF를 두고, 정지 물체는 속도 상태를 0으로 고정했습니다.
