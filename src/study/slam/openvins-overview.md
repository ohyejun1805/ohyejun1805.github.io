---
title: OpenVINS 전체 구조와 읽는 순서
summary: 실행 진입점부터 VioManager, State, Propagator, UpdaterMSCKF까지 OpenVINS의 MSCKF 처리 흐름을 파일 단위로 정리했습니다.
kind: 코드 읽기
source: 학부연구생
project_id: lab
group: OpenVINS 코드 읽기
order: 50
keywords: OpenVINS, MSCKF, VIO, 코드 구조
---
OpenVINS는 IMU와 카메라를 함께 써서 드론이나 로봇의 위치와 자세를 추정하는 VIO(Visual-Inertial Odometry) 오픈소스 플랫폼이고, 필터로 MSCKF(Multi-State Constraint Kalman Filter)를 씁니다. 이론으로 정리한 MSCKF가 실제 코드의 어디에 들어 있는지 확인하려고 저장소를 읽었습니다. 이 노트는 그때 만든 파일 지도와 읽는 순서입니다.

## 패키지 구성

저장소의 핵심은 세 패키지입니다. 필터 본체는 `ov_msckf`에 있고, 영상 처리와 공용 자료구조는 `ov_core`가, 초기화는 `ov_init`이 맡습니다.

| 패키지 | 맡은 일 | 관련 파일 |
|---|---|---|
| `ov_core` | 특징점 추출과 추적, 특징점 데이터베이스, 카메라 모델 | `track/TrackKLT`, `feat/FeatureDatabase` |
| `ov_init` | 시작 구간의 IMU와 영상으로 초기 자세, 속도, 바이어스 추정 | `init/InertialInitializer` |
| `ov_msckf` | 상태 정의, IMU 전파, 특징점 업데이트, ROS 연결 | `core/VioManager`, `state/State`, `state/Propagator`, `update/UpdaterMSCKF` |

## 측정값이 흐르는 순서

ROS 2 노드로 실행했을 때 IMU와 이미지가 들어와 추정값이 나오기까지의 경로입니다.

1. **진입점** (`ov_msckf/src/run_subscribe_msckf.cpp`): YAML 설정 파일을 읽어 `VioManagerOptions`를 만들고 `VioManager`와 `ROS2Visualizer`를 생성합니다. 토픽 구독을 설정한 뒤에는 executor가 콜백을 돌립니다.
2. **콜백** (`ROS2Visualizer`): IMU 메시지는 받는 즉시 `feed_measurement_imu()`로 넘깁니다. 이미지는 큐에 쌓아 두었다가 그 시각보다 늦은 IMU가 도착하면 `feed_measurement_camera()`로 넘깁니다. 이미지 시각까지 적분할 IMU가 먼저 있어야 하기 때문입니다.
3. **추적과 초기화** (`VioManager::track_image_and_update()`): 특징점을 추적하고, 초기화 전이면 초기화를 시도합니다. 초기화가 끝난 뒤에는 `do_feature_propagate_update()`를 부릅니다.
4. **전파와 클론 추가** (`Propagator::propagate_and_clone()`): 직전 상태 시각부터 이미지 시각까지 IMU를 적분해 상태 평균과 공분산(covariance)을 앞으로 옮깁니다. 그 시점의 IMU 자세는 클론(clone, 과거 자세의 복사본)으로 상태에 추가합니다.
5. **업데이트** (`UpdaterMSCKF::update()`): 추적이 끝난 특징점을 클론 자세들로 삼각측량하고, 재투영 잔차로 EKF 업데이트를 합니다.
6. **한계화** (`StateHelper::marginalize_old_clone()`): 클론 수가 `max_clone_size`(예제 설정 11)를 넘으면 가장 오래된 클론을 상태에서 뺍니다.

MSCKF의 예측, 클론 추가, 업데이트는 결국 세 함수에 모여 있습니다. `VioManager::do_feature_propagate_update()`가 순서를 정하고, `Propagator::propagate_and_clone()`이 예측을, `UpdaterMSCKF::update()`가 보정을 맡습니다.

### UpdaterMSCKF 안에서 일어나는 일

업데이트는 이 그룹에서 따로 노트로 정리하지 않았기 때문에 흐름만 적어 둡니다.

1. 특징점마다 클론 시각에 해당하는 관측만 남기고, 관측이 너무 적은 점은 뺍니다.
2. 클론 자세로 특징점의 3D 위치를 삼각측량하고 Gauss-Newton으로 다듬습니다.
3. 재투영 잔차와 Jacobian(편미분 행렬)을 만든 뒤 null space projection(영공간 투영)으로 특징점 위치 오차 항을 없앱니다. 특징점 위치를 상태에 넣지 않아도 되는 이유가 이것입니다.
4. 카이제곱 검사로 이상치를 거르고, 남은 측정을 QR 분해로 압축한 다음 `StateHelper::EKFUpdate()`로 칼만 업데이트를 합니다.

## 읽는 순서

| 순서 | 파일 | 확인할 것 |
|---|---|---|
| 1 | `ov_msckf/src/run_subscribe_msckf.cpp` | 설정 로드, 객체 생성, 구독 설정 |
| 2 | `ov_msckf/src/core/VioManager.h`, `VioManager.cpp` | 추적, 초기화, 전파, 업데이트, 한계화를 부르는 순서 |
| 3 | `ov_msckf/src/state/State.h`, `State.cpp` | 상태 벡터 구성, 클론, 공분산 초기값 |
| 4 | `ov_msckf/src/state/Propagator.h`, `Propagator.cpp` | IMU 측정 선택과 적분, 상태 천이 행렬, 클론 추가 |
| 5 | `ov_msckf/src/update/UpdaterMSCKF`, `UpdaterHelper` | 잔차와 Jacobian, null space projection, EKF 업데이트 |
| 6 | `ov_core/src/track/TrackKLT`, `ov_core/src/feat/FeatureDatabase` | 업데이트에 쓸 특징점이 만들어지고 조회되는 곳 |

전체 흐름을 먼저 따라간 다음 상태 구성과 전파를 자세히 봤습니다. 이 그룹의 다음 노트들이 2~4번을 다루고, 5번과 6번은 다음 단계로 남겨 두었습니다.

## 코드에서 보기

출처: OpenVINS `ov_msckf/src/run_subscribe_msckf.cpp`의 `main()` (GPL-3.0). ROS 2 경로만 남기고 줄였으며 주석은 한국어로 바꿨습니다.

```cpp
int main(int argc, char **argv) {
  // 설정 파일 경로는 실행 인자나 ROS 2 파라미터로 받는다
  std::string config_path = "unset_path_to_config.yaml";
  if (argc > 1) {
    config_path = argv[1];
  }
  rclcpp::init(argc, argv);
  rclcpp::NodeOptions options;
  options.allow_undeclared_parameters(true);
  options.automatically_declare_parameters_from_overrides(true);
  auto node = std::make_shared<rclcpp::Node>("run_subscribe_msckf", options);
  node->get_parameter<std::string>("config_path", config_path);

  // YAML 설정을 읽어 VIO 시스템(VioManager)을 만든다
  auto parser = std::make_shared<ov_core::YamlParser>(config_path);
  parser->set_node(node);
  VioManagerOptions params;
  params.print_and_load(parser);
  params.use_multi_threading_subs = true;
  sys = std::make_shared<VioManager>(params);

  // 토픽을 구독하고, 받은 IMU와 이미지를 sys에 넘겨 줄 객체
  viz = std::make_shared<ROS2Visualizer>(node, sys);
  viz->setup_subscribers(parser);

  // 콜백을 여러 스레드에서 처리한다
  rclcpp::executors::MultiThreadedExecutor executor;
  executor.add_node(node);
  executor.spin();

  // ... 종료 처리 ...
}
```

`sys`가 `VioManager`이고 `viz`가 `ROS2Visualizer`입니다. 노드가 시작된 뒤의 처리는 모두 `viz`의 콜백이 `sys`의 `feed_measurement_imu()`, `feed_measurement_camera()`를 부르는 데서 시작합니다.

## 공부한 맥락

학부연구생 활동에서 드론 자율비행과 VIO를 공부하던 중에 읽었습니다. VIO 노트에서 MSCKF의 개념(클론으로 과거 자세를 기억하고, 특징점은 null space projection으로 상태에서 빼는 방식)과 칼만 필터의 예측식($\mathbf{P}=\mathbf{F}\mathbf{P}\mathbf{F}^\top+\mathbf{Q}$)을 정리한 뒤, 같은 내용이 코드에서 어떤 함수로 구현되는지 연결해 보는 것이 목적이었습니다.

## 정리

| 궁금한 것 | 볼 곳 |
|---|---|
| 측정값은 어디로 들어오나 | `ROS2Visualizer` 콜백에서 `VioManager::feed_measurement_imu()`, `feed_measurement_camera()` |
| 무엇을 추정하나 | `State` (IMU 상태, 클론, SLAM 특징점, 보정 변수, 공분산) |
| 예측은 어디서 하나 | `Propagator::propagate_and_clone()` |
| 보정은 어디서 하나 | `UpdaterMSCKF::update()`, `StateHelper::EKFUpdate()` |
| 상태 크기는 어떻게 유지하나 | `StateHelper::marginalize_old_clone()` |
