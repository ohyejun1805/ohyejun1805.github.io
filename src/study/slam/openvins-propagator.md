---
title: Propagator와 IMU 전파
summary: IMU 측정으로 상태의 평균과 공분산을 다음 카메라 시각까지 옮기는 Propagator 클래스를, 데이터 관리, 전파, 자코비안, 평균 적분 순서로 정리했습니다.
kind: 코드 읽기
source: 학부연구생
project_id: lab
group: OpenVINS 코드 읽기
order: 75
keywords: Propagator, IMU 전파, 상태 천이 행렬, RK4, 선형 보간
---
`Propagator`는 EKF의 예측 단계를 맡는 클래스입니다. 카메라 영상이 들어오면, 직전 상태 시각부터 영상 시각까지 들어온 IMU 측정을 모아 상태의 평균과 공분산을 앞으로 옮기고, 그 시점의 IMU 자세를 슬라이딩 윈도우에 복제본(clone)으로 남깁니다.

## 생성자: 노이즈를 분산으로

```cpp
Propagator(NoiseManager noises, double gravity_mag) : _noises(noises), cache_imu_valid(false) {
  _noises.sigma_w_2  = std::pow(_noises.sigma_w, 2);   // 자이로 백색 노이즈
  _noises.sigma_a_2  = std::pow(_noises.sigma_a, 2);   // 가속도계 백색 노이즈
  _noises.sigma_wb_2 = std::pow(_noises.sigma_wb, 2);  // 자이로 편향 랜덤워크
  _noises.sigma_ab_2 = std::pow(_noises.sigma_ab, 2);  // 가속도계 편향 랜덤워크
  last_prop_time_offset = 0.0;
  _gravity << 0.0, 0.0, gravity_mag;
}
```

설정 파일에는 표준편차가 들어 있으므로 제곱해 분산으로 바꿔 둡니다. 이 네 값이 나중에 이산 노이즈 공분산 $\mathbf{Q}_d$를 만드는 재료입니다. 중력은 전역 좌표계의 z축 방향으로 둡니다(보통 9.81).

## IMU 데이터 관리

| 함수 | 하는 일 |
|---|---|
| `feed_imu` | 새 IMU 측정을 벡터에 넣고, 기준 시각보다 0.1초 이상 오래된 측정을 지웁니다. 다른 스레드와 겹치지 않게 mutex로 잠급니다 |
| `clean_old_imu_measurements` | 주어진 시각보다 오래된 측정을 제거합니다 |
| `invalidate_cache` | 빠른 전파에 쓰던 캐시를 무효로 표시합니다 |
| `select_imu_readings` | 전파 구간에 해당하는 측정만 고르고, 구간 양 끝은 선형 보간으로 만듭니다 |

IMU는 빠르지만 연속으로 들어오지는 않습니다. 카메라 시각이 두 IMU 측정 사이에 걸치면, 앞뒤 측정을 직선으로 이어 그 시각의 값을 추정해 구간의 시작과 끝을 정확히 맞춥니다.

## 전파 함수 두 가지

| 함수 | 상태를 바꾸는가 | 쓰임 |
|---|---|---|
| `propagate_and_clone` | 예 | 카메라 시각까지 평균과 공분산을 전파한 뒤, 현재 IMU 자세를 상태에 clone으로 추가 |
| `fast_state_propagate` | 아니오 | 현재 상태의 복사본만 미래로 전파해, 갱신 사이사이에 IMU 주기의 빠른 자세를 제공 |

`propagate_and_clone`에서 해당 구간에 IMU 측정이 없으면 미래로 외삽합니다. 타임스탬프는 카메라 시계 기준으로 들어오므로, 카메라와 IMU 사이의 시간 오프셋을 반영해 IMU 시계로 바꿔 계산합니다.

## 구간 하나의 예측: `predict_and_compute`

인접한 두 IMU 측정(`data_minus`, `data_plus`) 사이 구간마다 다음을 계산합니다.

- 새 평균: 구간 동안 IMU가 잰 각속도와 가속도로 자세, 위치, 속도를 적분합니다.
- 상태 천이 행렬 $\mathbf{\Phi}$: 이 구간에서 오차가 어떻게 번지는지 나타냅니다.
- 이산 노이즈 공분산 $\mathbf{Q}_d$: 이 구간 동안 노이즈가 더하는 불확실성입니다.

구간을 모두 이어 붙인 뒤 공분산을 $\mathbf{P} \leftarrow \mathbf{\Phi}\mathbf{P}\mathbf{\Phi}^\top + \mathbf{Q}_d$로 갱신합니다.

### 평균을 적분하는 두 방식

| 함수 | 방식 | 특징 |
|---|---|---|
| `predict_mean_discrete` | 구간 동안 각속도와 가속도가 일정하다고 보고 한 번에 계산 | 빠르고 단순 |
| `predict_mean_rk4` | 4차 룽게-쿠타. 시작, 중간 두 번, 끝의 기울기 네 개를 가중 평균 | 곡선 운동을 더 정확히 따라감 |

### 자코비안 함수

IMU 내부 파라미터까지 온라인으로 추정할 때, 그 파라미터가 오차에 미치는 영향을 자코비안으로 계산합니다.

| 함수 | 대상 |
|---|---|
| `compute_H_Dw` | 자이로 내부 파라미터 $D_w$(축 비틀림, scale) |
| `compute_H_Da` | 가속도계 내부 파라미터 $D_a$ |
| `compute_H_Tg` | 자이로의 중력 민감도 $T_g$ |

> 이 오차들을 모델에 넣지 않으면 작은 편향이 적분되며 계속 쌓여, 드론의 추정 위치가 실제와 점점 멀어집니다.

## 정리

IMU 측정을 모으고(`feed_imu`), 구간을 자르고(`select_imu_readings`), 구간마다 평균과 $\mathbf{\Phi}$, $\mathbf{Q}_d$를 구해(`predict_and_compute`) 공분산을 전파한 뒤, clone을 남깁니다(`propagate_and_clone`). 이 clone들이 [VioManager](../openvins-viomanager/)의 MSCKF 갱신에서 같은 특징점을 본 여러 시점으로 쓰입니다.
