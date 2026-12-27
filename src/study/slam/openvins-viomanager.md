---
title: VioManager 처리 흐름
summary: IMU와 이미지가 들어온 뒤 특징점 추적, 초기화, 전파, MSCKF 업데이트, 한계화로 이어지는 VioManager의 호출 순서를 정리했습니다.
kind: 코드 읽기
source: 학부연구생
project_id: lab
group: OpenVINS 코드 읽기
order: 60
keywords: VioManager, 특징점 분류, MSCKF 업데이트, 한계화
---
`VioManager`는 OpenVINS의 중심 클래스입니다. 필터 상태와 특징점 추적기, 전파기, 업데이트기를 모두 갖고 있고, 들어온 IMU와 이미지를 알맞은 객체에 넘겨 예측과 보정을 진행시킵니다. 코드는 `ov_msckf/src/core/VioManager.h`와 `VioManager.cpp`에 있고, 초기화와 재삼각측량 같은 보조 함수는 `VioManagerHelper.cpp`에 있습니다.

## 갖고 있는 객체

| 멤버 | 클래스 | 역할 |
|---|---|---|
| `state` | `State` | 현재 추정값과 공분산 |
| `trackFEATS` | `TrackKLT` 또는 `TrackDescriptor` | 특징점 추출과 추적 |
| `trackARUCO` | `TrackAruco` | ArUco 마커 추적(설정 시) |
| `propagator` | `Propagator` | IMU 전파와 클론 추가 |
| `initializer` | `InertialInitializer` | 초기 자세, 속도, 바이어스 추정 |
| `updaterMSCKF` | `UpdaterMSCKF` | MSCKF 특징점으로 상태 보정 |
| `updaterSLAM` | `UpdaterSLAM` | SLAM 특징점 보정과 상태 추가 |
| `updaterZUPT` | `UpdaterZeroVelocity` | 정지했을 때 속도 0을 측정으로 쓰는 ZUPT(zero velocity update), 설정 시 |

## 생성자

생성자는 시스템이 시작될 때 한 번 실행되며 다음 순서로 준비합니다.

1. 설정값을 읽고 출력합니다(`print_and_load_estimator()`, `print_and_load_noise()`, `print_and_load_state()`, `print_and_load_trackers()`).
2. OpenCV 스레드 수를 정하고 난수 시드를 0으로 고정합니다. 같은 데이터를 넣으면 같은 결과가 나오게 하기 위해서입니다.
3. `State`를 만들고 보정 변수(IMU 내부 파라미터, 카메라와 IMU 사이 시간 오프셋, 카메라 내부와 외부 파라미터)에 설정 파일 값을 넣습니다. 이때 `set_value()`와 `set_fej()`를 함께 부릅니다.
4. 특징점 추적기를 만듭니다. `use_klt`가 켜져 있으면 `TrackKLT`, 아니면 ORB 디스크립터 매칭을 쓰는 `TrackDescriptor`입니다. 초기화 전에는 `init_max_features`를 카메라 수로 나눈 개수만 추적해 계산을 줄입니다.
5. `Propagator`, `InertialInitializer`, `UpdaterMSCKF`, `UpdaterSLAM`을 만들고, `try_zupt`가 켜져 있으면 `UpdaterZeroVelocity`도 만듭니다.

FEJ(First-Estimate Jacobian)는 Jacobian을 계산할 때 변수의 최신 추정값 대신 처음 추정값을 쓰는 기법입니다. 선형화 지점이 계속 바뀌면 필터가 원래 관측할 수 없는 방향(전역 위치와 yaw)에 대해서도 정보를 얻은 것처럼 계산해 공분산이 지나치게 작아집니다. FEJ는 이런 비일관성(inconsistency)을 줄이기 위한 것이고, 그래서 보정 변수의 초기값도 추정값과 FEJ 값에 같이 넣습니다.

KLT(Kanade-Lucas-Tomasi) 추적은 특징점 주변 작은 창(window)의 밝기 패턴이 다음 프레임에서 어디로 옮겨 갔는지 찾는 광류(optical flow) 방식입니다. 프레임마다 디스크립터를 계산해 맞추는 방식보다 가볍습니다. `TrackKLT`는 이미지를 격자로 나눠 FAST 코너를 고르게 뽑고(예제 설정은 5×5 격자), OpenCV `calcOpticalFlowPyrLK`에 15×15 창과 5단 이미지 피라미드를 써서 추적합니다.

## 측정값을 받는 함수

- `feed_measurement_imu()`: 먼저 IMU 버퍼에 남겨 둘 가장 오래된 시각을 정합니다. 평소에는 가장 오래된 클론 시각이고, 초기화 전이면 초기화 창 길이(`init_window_time`)만큼 앞선 시각입니다. 측정은 `Propagator`에 넘기고, 초기화 전이면 `InertialInitializer`에도, ZUPT를 쓰는 중이면 `UpdaterZeroVelocity`에도 넘깁니다.
- `feed_measurement_camera()`: 헤더에서 바로 `track_image_and_update()`를 부릅니다.
- `feed_measurement_simulation()`: 시뮬레이터가 만든 특징점 픽셀 좌표를 `TrackSIM`에 바로 넣습니다. 영상 처리가 필요 없으므로 크기만 맞춘 빈 이미지로 `CameraData`를 채워 `do_feature_propagate_update()`에 넘깁니다. 이 경로는 시스템이 이미 초기화되어 있어야 하고, 아니면 오류를 내고 끝납니다.

## 이미지 한 장의 처리 순서

`track_image_and_update()`는 이미지가 들어올 때마다 다음을 합니다.

1. **입력 확인**: 카메라 ID가 비어 있지 않은지, ID 수와 이미지 수가 같은지 `assert`로 확인합니다.
2. **다운샘플링**: `downsample_cameras`가 켜져 있으면 `cv::pyrDown`으로 이미지와 마스크를 가로세로 절반으로 줄입니다. 해상도가 높을수록 추적 계산이 늘어나기 때문입니다.
3. **특징점 추적**: `trackFEATS->feed_new_camera()`를 부릅니다. 초기화 후 ArUco 추적기가 있으면 그것도 실행합니다.
4. **영속도 업데이트**: ZUPT를 쓰는 중이면 정지 여부를 확인합니다. 정지로 판단되면 속도가 0이라는 가상 측정으로 상태를 보정하고, 오래된 IMU 측정을 정리한 뒤 이 프레임의 처리를 끝냅니다.
5. **초기화**: 아직 초기화 전이면 `try_to_initialize()`를 부르고, 실패하면 여기서 끝냅니다.
6. **전파와 업데이트**: `do_feature_propagate_update()`를 부릅니다.

## 초기화

`try_to_initialize()`(`VioManagerHelper.cpp`)는 다음과 같이 동작합니다.

- 멀티스레드 구독 설정에서는 초기화를 별도 스레드에서 돌립니다. 초기화가 도는 동안 들어온 이미지 시각은 큐에 쌓아 둡니다.
- ZUPT를 쓰지 않으면 `InertialInitializer`는 정지해 있다가 움직이기 시작하는 순간(jerk)을 기다렸다가 초기화합니다. ZUPT를 쓰면 정지 구간은 ZUPT가 처리하므로 기다리지 않습니다.
- 성공하면 초기화기가 계산한 공분산을 `StateHelper::set_initial_covariance()`로 넣고 상태 시각을 정합니다. 그 이전의 특징점 관측은 지우고, 추적할 특징점 수를 설정값(`num_pts`)까지 늘립니다.
- 마지막으로 초기화 시각 이후에 쌓인 이미지 시각까지 `propagate_and_clone()`과 `marginalize_old_clone()`을 반복해, 상태가 현재 시각을 따라잡게 합니다.

## 전파와 업데이트

`do_feature_propagate_update()`는 MSCKF의 한 주기를 담은 함수입니다.

1. **전파와 클론 추가**: 이미지 시각이 상태 시각보다 이르면 순서가 뒤바뀐 것이므로 경고하고 끝냅니다. 시각이 다르면 `propagate_and_clone()`으로 이미지 시각까지 전파하고 클론을 하나 추가합니다.
2. **클론 수 확인**: 클론이 5개(`max_clone_size`가 더 작으면 그 값)보다 적으면 삼각측량할 시점이 부족하므로 업데이트 없이 끝냅니다.
3. **특징점 분류**: 특징점 데이터베이스에서 업데이트에 쓸 특징점을 아래 표처럼 나눕니다. lost와 marg에 모두 든 점은 lost에서 빼서 한 번만 쓰이게 합니다.
4. **SLAM 특징점 정리**: 그 점을 보던 카메라의 현재 프레임에서 추적이 끊겼거나 업데이트에 두 번 이상 실패한 SLAM 특징점은 `marginalize_slam()`으로 상태에서 뺍니다. 남은 SLAM 특징점은 이미 상태에 있는 것과 새로 넣을 것으로 나눕니다.
5. **MSCKF 업데이트**: lost, marg, max track 특징점을 합쳐 추적 길이순으로 정렬합니다. 개수가 `max_msckf_in_update`를 넘으면 짧은 쪽부터 버리고 `updaterMSCKF->update()`를 부릅니다.
6. **SLAM 업데이트**: 기존 SLAM 특징점은 `max_slam_in_update`개씩 나눠 `updaterSLAM->update()`로 보정하고, 새 SLAM 특징점은 `delayed_init()`으로 상태에 추가합니다.
7. **재삼각측량**: 기준 카메라(0번) 프레임이면 `retriangulate_active_tracks()`로 지금 추적 중인 점들을 다시 삼각측량합니다. 결과는 시각화와 루프 클로저용 정보 발행에 쓰입니다. 업데이트에 쓴 MSCKF 특징점에는 삭제 표시(`to_delete`)를 합니다.
8. **정리와 한계화**: 쓴 특징점을 데이터베이스에서 지우고(`cleanup()`), 곧 사라질 클론을 기준으로 삼던 SLAM 특징점의 기준 자세를 옮깁니다(`change_anchors()`). 한계화 시각 이전의 관측을 지운 뒤 `marginalize_old_clone()`으로 가장 오래된 클론을 뺍니다.
9. **기록**: `rT1`부터 `rT7`까지 단계마다 찍어 둔 시각으로 처리 시간을 출력하고, 이동 거리와 현재 상태를 출력합니다.

| 묶음 | 고르는 기준 | 쓰는 곳 |
|---|---|---|
| `feats_lost` | 최신 프레임에서 추적이 끊긴 특징점(`features_not_containing_newer()`) | MSCKF 업데이트 |
| `feats_marg` | 곧 한계화될 가장 오래된 클론 시각에 관측이 있는 특징점(`features_containing(margtimestep())`) | MSCKF 업데이트 |
| `feats_maxtracks` | `feats_marg` 중 관측 수가 `max_clone_size`를 넘어 윈도우 전체에서 추적된 특징점 | SLAM 특징점 후보, 남으면 MSCKF 업데이트 |
| `feats_slam` | 이미 상태에 있는 SLAM 특징점과 새로 SLAM 특징점이 될 점 | SLAM 업데이트 |

SLAM 특징점 자리가 남아 있고 초기화 후 `dt_slam_delay`초가 지났으면, `feats_maxtracks`의 뒤쪽에서 필요한 만큼 SLAM 특징점으로 옮깁니다. 윈도우 내내 보인 점은 앞으로도 보일 가능성이 높아서, 3D 위치를 상태에 남겨 두면 윈도우가 지나간 뒤에도 제약을 줍니다. MSCKF 특징점은 업데이트에 한 번 쓰고 버리지만, SLAM 특징점은 상태에 남아 계속 보정됩니다.

## 코드에서 보기

출처: OpenVINS `ov_msckf/src/core/VioManager.cpp`의 `do_feature_propagate_update()` (GPL-3.0). 흐름이 보이도록 줄였고 주석은 한국어로 바꿨습니다.

```cpp
void VioManager::do_feature_propagate_update(const ov_core::CameraData &message) {
  // 1. 이미지 시각까지 전파하고 클론을 하나 추가한다
  if (state->_timestamp != message.timestamp) {
    propagator->propagate_and_clone(state, message.timestamp);
  }
  // 삼각측량할 만큼 클론이 쌓이기 전에는 업데이트하지 않는다
  if ((int)state->_clones_IMU.size() < std::min(state->_options.max_clone_size, 5)) {
    return;
  }

  // 2. 추적이 끊긴 점과, 가장 오래된 클론에 관측이 있는 점을 고른다
  std::vector<std::shared_ptr<Feature>> feats_lost, feats_marg, feats_slam;
  feats_lost = trackFEATS->get_feature_database()->features_not_containing_newer(state->_timestamp, false, true);
  if ((int)state->_clones_IMU.size() > state->_options.max_clone_size || (int)state->_clones_IMU.size() > 5) {
    feats_marg = trackFEATS->get_feature_database()->features_containing(state->margtimestep(), false, true);
    // ... ArUco 특징점 ...
  }
  // ... 중복 제거, max track 점을 SLAM 후보로 분리, SLAM 특징점 정리 ...

  // 3. MSCKF 업데이트: 추적이 짧은 점이 앞, 긴 점이 뒤에 오도록 정렬
  std::sort(featsup_MSCKF.begin(), featsup_MSCKF.end(), compare_feat);
  if ((int)featsup_MSCKF.size() > state->_options.max_msckf_in_update)
    featsup_MSCKF.erase(featsup_MSCKF.begin(), featsup_MSCKF.end() - state->_options.max_msckf_in_update);
  updaterMSCKF->update(state, featsup_MSCKF);
  propagator->invalidate_cache();

  // 4. SLAM 특징점 보정과 새 SLAM 특징점 추가
  // ... updaterSLAM->update(), updaterSLAM->delayed_init() ...

  // 5. 쓴 관측을 정리하고 가장 오래된 클론을 한계화한다
  trackFEATS->get_feature_database()->cleanup();
  updaterSLAM->change_anchors(state);
  // ... 한계화 시각 이전 관측 삭제 ...
  StateHelper::marginalize_old_clone(state);
  // ... 처리 시간과 상태 출력 ...
}
```

## 한계화를 하는 이유

코드를 읽으며 가장 궁금했던 것은 마지막의 `marginalize_old_clone()`, 즉 한계화(marginalization)를 왜 하느냐였습니다.

### 클론을 계속 쌓을 수 없는 이유

이미지가 들어올 때마다 6차원 자세인 클론이 하나씩 상태에 붙습니다. 상태 차원($N$)이 커지면 공분산($N \times N$)의 메모리와 EKF 업데이트 계산량도 빠르게 커집니다. 그래서 OpenVINS는 최근 `max_clone_size`개(예제 설정 11개)의 클론만 남기는 슬라이딩 윈도우(sliding window)를 씁니다. 새 클론이 들어와 개수를 넘으면 가장 오래된 클론을 뺍니다.

### 지우면 정보도 사라질까

오래된 클론을 지우면 그 클론을 거쳐 얻은 정보까지 잃을 것 같지만, 변수를 어떻게 지우느냐에 따라 다릅니다. 연립방정식으로 보면 차이가 분명합니다.

$$
x + y = 5,\qquad y + z = 7
$$

여기서 오래된 변수 y를 없애고 싶다고 합시다. y가 들어간 식을 그냥 버리면 x와 z 사이의 관계도 같이 사라집니다. 반면 둘째 식을 y에 대해 풀어 첫째 식에 대입하면 y는 사라지고 x와 z의 관계는 남습니다.

$$
x + (7 - z) = 5 \;\Rightarrow\; x - z = -2
$$

이처럼 변수는 없애고 그 변수가 이어 주던 관계는 남기는 것이 한계화입니다.

### OpenVINS에서는 행과 열을 지우면 끝난다

OpenVINS의 `StateHelper::marginalize()`가 하는 일은 공분산에서 지울 변수의 행과 열을 빼고, 그 뒤에 있던 변수들의 인덱스를 앞으로 당기는 것뿐입니다. 지울 변수($\mathbf{x}_m$)와 그 앞뒤 변수($\mathbf{x}_1$, $\mathbf{x}_2$)로 나누어 쓰면 다음과 같습니다.

$$
\begin{bmatrix}
\mathbf{P}_{11} & \mathbf{P}_{1m} & \mathbf{P}_{12}\\
\mathbf{P}_{m1} & \mathbf{P}_{mm} & \mathbf{P}_{m2}\\
\mathbf{P}_{21} & \mathbf{P}_{2m} & \mathbf{P}_{22}
\end{bmatrix}
\;\longrightarrow\;
\begin{bmatrix}
\mathbf{P}_{11} & \mathbf{P}_{12}\\
\mathbf{P}_{21} & \mathbf{P}_{22}
\end{bmatrix}
$$

이것으로 충분한 이유는 가우시안 분포에서 일부 변수를 한계화한 결과가 공분산의 나머지 블록과 정확히 같기 때문입니다. 지워지는 클론이 이어 주던 관계는 이미 남은 변수 사이의 교차 공분산($\mathbf{P}_{12}$)에 들어 있습니다. 연립방정식 비유로 말하면 x와 z의 관계식이 미리 계산되어 저장되어 있는 셈입니다.

반대로 VINS-Mono처럼 정보 행렬(information matrix, $\boldsymbol{\Lambda}$)로 최적화하는 슬라이딩 윈도우 방식은 같은 일을 Schur complement로 해야 합니다. 남길 변수를 r, 지울 변수를 m이라 하면 남은 변수의 정보 행렬은 다음과 같고, 이것이 다음 최적화의 사전 정보(prior)가 됩니다.

$$
\boldsymbol{\Lambda}' = \boldsymbol{\Lambda}_{rr} - \boldsymbol{\Lambda}_{rm}\,\boldsymbol{\Lambda}_{mm}^{-1}\,\boldsymbol{\Lambda}_{mr}
$$

### 관측은 지우기 전에 먼저 쓴다

MSCKF가 정보를 잃지 않게 하는 또 하나의 장치는 순서입니다. 한계화될 클론 시각에 관측이 있는 특징점(`feats_marg`)을 같은 주기의 MSCKF 업데이트에 먼저 넣습니다. 그 관측이 주는 제약을 남은 클론들의 추정값과 공분산에 반영한 다음에 클론을 지웁니다.

## 정리

- `VioManager`는 상태와 모든 알고리즘 객체를 갖고 측정값을 나눠 주는 관리자입니다.
- 이미지 한 장은 추적, ZUPT(설정 시), 초기화, 전파와 클론 추가, MSCKF 업데이트, SLAM 업데이트, 한계화 순서로 처리됩니다.
- MSCKF 업데이트에는 추적이 끊긴 점(lost)과 가장 오래된 클론에 걸린 점(marg)을 쓰고, 윈도우 내내 추적된 점 일부는 SLAM 특징점이 됩니다.
- 한계화는 상태 크기를 일정하게 유지하기 위한 것이고, 공분산 형태의 EKF에서는 행과 열을 지우는 것만으로 정확한 한계화가 됩니다.
