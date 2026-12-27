---
title: State 클래스와 공분산 초기값
summary: OpenVINS가 추정하는 상태 벡터의 구성과, State 생성자가 공분산 행렬에 넣는 초기 불확실성을 변수별로 정리했습니다.
kind: 코드 읽기
source: 학부연구생
project_id: lab
group: OpenVINS 코드 읽기
order: 70
keywords: State, 상태 벡터, 공분산, 온라인 캘리브레이션
---
`State`는 필터가 추정하는 모든 값을 담는 클래스입니다(`ov_msckf/src/state/State.h`, `State.cpp`). IMU 상태, 과거 자세를 기억하는 클론, SLAM 특징점, 동작 중에 함께 추정하는 보정 변수(online calibration)와 이 모두의 공분산이 여기에 있습니다. 예측과 업데이트는 결국 이 객체를 바꾸는 일이라서, 상태 벡터의 순서를 알아야 Propagator와 Updater 코드가 읽힙니다.

## 상태 변수

| 멤버 | 내용 | 오차 상태 크기 | 상태에 들어가는 조건 |
|---|---|---|---|
| `_imu` | 자세 ${}^{I}_{G}\bar{q}$, 위치 ${}^{G}\mathbf{p}_{I}$, 속도 ${}^{G}\mathbf{v}_{I}$, 자이로 바이어스 $\mathbf{b}_g$, 가속도계 바이어스 $\mathbf{b}_a$ | 15 | 항상, 맨 앞 |
| `_clones_IMU` | 이미지 시각마다 복사해 둔 IMU 자세 | 클론당 6 | 전파 때마다 추가, 한계화로 제거 |
| `_features_SLAM` | 오래 추적된 특징점의 3D 위치 | 점당 3(기본 표현) | SLAM 특징점으로 정해질 때 |
| `_calib_dt_CAMtoIMU` | 카메라와 IMU 사이 시간 오프셋 | 1 | `do_calib_camera_timeoffset` |
| `_calib_IMUtoCAM` | 카메라별 외부 파라미터(IMU에 대한 회전과 위치) | 카메라당 6 | `do_calib_camera_pose` |
| `_cam_intrinsics` | 카메라별 내부 파라미터(초점거리 2, 주점 2, 왜곡 계수 4) | 카메라당 8 | `do_calib_camera_intrinsics` |
| `_calib_imu_dw`, `_calib_imu_da` | 자이로와 가속도계의 스케일 오차, 축 틀어짐 | 각 6 | `do_calib_imu_intrinsics` |
| `_calib_imu_tg` | 자이로의 중력 민감도 | 9 | 위 옵션과 `do_calib_imu_g_sensitivity` |
| `_calib_imu_GYROtoIMU` 또는 `_calib_imu_ACCtoIMU` | 자이로(Kalibr 모델) 또는 가속도계(RPNG 모델)와 IMU 기준 좌표계 사이 회전 | 3 | `do_calib_imu_intrinsics` |

IMU 자세는 쿼터니언(값 4개)으로 저장하지만 오차 상태는 3차원이라, IMU 오차 상태는 15차원이 됩니다. 시간 오프셋($t_d$)은 카메라 시각에 더하면 IMU 시각이 되는 값입니다($t_{imu} = t_{cam} + t_d$).

IMU 내부 파라미터는 값싼 MEMS IMU의 결함을 다룹니다. 세 축이 정확히 직교하지 않거나 축마다 스케일이 조금씩 다른 문제는 삼각 행렬(`_calib_imu_dw`, `_calib_imu_da`)로, 가속도가 자이로 출력에 섞여 드는 중력 민감도(g-sensitivity)는 3×3 행렬(`_calib_imu_tg`)로 나타냅니다. `_cam_intrinsics_cameras`는 상태 벡터에 들어가지 않는 카메라 모델 객체입니다. 투영과 왜곡 보정 계산에 쓰이고, 카메라 내부 파라미터를 보정하는 중이면 업데이트 뒤에 새 값으로 바뀝니다.

## 상태 벡터와 공분산의 모양

생성자가 끝난 직후에는 아직 클론과 SLAM 특징점이 없으므로, 상태 벡터는 IMU와 보정 변수로만 이루어집니다. 블록 크기는 위 표와 같고, IMU 내부 파라미터 블록은 15차원(중력 민감도까지 추정하면 24차원)입니다.

$$
\mathbf{x} =
\begin{bmatrix}
\mathbf{x}_{I} \\ \mathbf{x}_{I,\text{calib}} \\ t_d \\ \mathbf{x}_{C,\text{ext}} \\ \mathbf{x}_{C,\text{int}}
\end{bmatrix}
$$

변수는 `_variables`에 추가될 때마다 `current_id`가 크기만큼 늘어나 자기 자리(`local_id`)를 받습니다. 이 순서가 곧 공분산 행렬의 행과 열 순서입니다. IMU 내부 파라미터를 IMU 바로 뒤에 두는 이유는 전파할 때 IMU와 함께 변하면서 서로 상관을 갖게 되기 때문입니다. `StateHelper::EKFPropagation()`은 전파되는 변수들이 공분산에서 연속된 자리에 있어야만 동작합니다.

생성 직후의 공분산은 대각 블록만 채워진 block diagonal 행렬입니다. 변수들 사이에 아직 상관이 없다고 보고 시작한다는 뜻입니다.

$$
\mathbf{P}_0 = \operatorname{diag}\left(\mathbf{P}_{I},\ \mathbf{P}_{I,\text{calib}},\ P_{t_d},\ \mathbf{P}_{C,\text{ext}},\ \mathbf{P}_{C,\text{int}}\right)
$$

클론은 이후 `propagate_and_clone()`이 실행될 때마다 공분산의 맨 끝에 붙고, 한계화될 때 빠집니다. 공분산(`_Cov`)과 변수 목록(`_variables`)은 `private`이고 `StateHelper`만 friend로 접근할 수 있습니다. 변수를 넣거나 뺄 때 공분산도 반드시 함께 고치도록 강제하는 설계입니다.

## 공분산 초기값

생성자는 먼저 공분산 전체를 표준편차 0.001에 해당하는 값($10^{-6}\mathbf{I}$)으로 채우고, 보정 옵션이 켜진 변수 블록만 사전 불확실성(prior)으로 덮어씁니다. 모든 보정 옵션을 켜고 카메라 1대, Kalibr IMU 모델을 쓴다고 가정해, 생성자 코드를 따라가며 대각 값을 직접 계산해 보았습니다. 인덱스는 코드의 `current_id`처럼 0부터 셉니다.

| 인덱스 | 변수 | 표준편차 | 대각 값 | 뜻 |
|---|---|---|---|---|
| 0~14 | `_imu` | 0.001 | $10^{-6}$ | 자세, 위치, 속도, 두 바이어스 |
| 15~20 | `_calib_imu_dw` | 0.005 | $2.5\times10^{-5}$ | 자이로 스케일, 축 틀어짐 |
| 21~26 | `_calib_imu_da` | 0.008 | $6.4\times10^{-5}$ | 가속도계 스케일, 축 틀어짐 |
| 27~35 | `_calib_imu_tg` | 0.005 | $2.5\times10^{-5}$ | 자이로 중력 민감도 |
| 36~38 | `_calib_imu_GYROtoIMU` | 0.005 rad | $2.5\times10^{-5}$ | 자이로와 IMU 좌표계 사이 회전 |
| 39 | `_calib_dt_CAMtoIMU` | 0.01 s | $10^{-4}$ | 카메라와 IMU 시간 오프셋 |
| 40~42 | `_calib_IMUtoCAM` 회전 | 0.005 rad | $2.5\times10^{-5}$ | 카메라 장착 각도 |
| 43~45 | `_calib_IMUtoCAM` 위치 | 0.015 m | $2.25\times10^{-4}$ | 카메라 장착 위치 |
| 46~49 | `_cam_intrinsics` 앞 4개 | 1 px | $1$ | 초점거리 $f_x, f_y$, 주점 $c_x, c_y$ |
| 50~53 | `_cam_intrinsics` 뒤 4개 | 0.005 | $2.5\times10^{-5}$ | 왜곡 계수 |

값을 물리 단위로 바꿔 보면 의미가 잘 보입니다. 초점거리와 주점은 1 px, 카메라 장착 위치는 1.5 cm, 장착 각도는 약 0.3도(0.005 rad), 시간 오프셋은 10 ms 정도의 오차를 처음에 허용한다는 뜻입니다.

IMU 블록 값은 자리만 잡아 두는 값입니다. 초기화가 성공하면 `try_to_initialize()`가 초기화기에서 받은 공분산으로 이 블록을 다시 씁니다. 옵션을 끈 변수는 상태 벡터에 들어가지 않고 설정 파일 값으로 고정되며, 그만큼 뒤 변수들의 인덱스가 앞으로 당겨집니다. 예를 들어 EuRoC 예제 설정은 IMU 내부 파라미터 보정을 끄므로, IMU 바로 다음인 15번에 시간 오프셋이 옵니다.

## 보조 함수

| 함수 | 하는 일 |
|---|---|
| `margtimestep()` | 다음에 한계화할 클론 시각을 돌려줍니다. 슬라이딩 윈도우라서 가장 오래된 클론이며, 키프레임 방식이라면 다른 기준으로 고를 수 있다는 주석이 있습니다. |
| `max_covariance_size()` | 현재 공분산 행렬의 크기(행 수)를 돌려줍니다. |
| `Dm(model, vec)` | 6개 값으로 3×3 삼각 행렬을 만듭니다. Kalibr 모델은 하삼각, RPNG 모델은 상삼각을 열 순서로 채웁니다. |
| `Tg(vec)` | 9개 값을 열 순서로 채워 3×3 중력 민감도 행렬을 만듭니다. |
| `imu_intrinsic_size()` | IMU 내부 파라미터의 오차 상태 크기입니다. 보정하면 15, 중력 민감도까지 하면 24, 끄면 0입니다. Propagator가 상태 천이 행렬의 크기를 정할 때 씁니다. |

`Dm()`이 만드는 두 모델의 행렬은 다음과 같습니다(`vec`의 원소: $d_1, \dots, d_6$).

$$
\mathbf{D}_{\text{Kalibr}} =
\begin{bmatrix} d_1 & 0 & 0 \\ d_2 & d_4 & 0 \\ d_3 & d_5 & d_6 \end{bmatrix},
\qquad
\mathbf{D}_{\text{RPNG}} =
\begin{bmatrix} d_1 & d_2 & d_4 \\ 0 & d_3 & d_5 \\ 0 & 0 & d_6 \end{bmatrix}
$$

IMU 내부 파라미터의 15차원은 자이로 행렬 6, 가속도계 행렬 6, 두 센서 좌표계 사이 회전 3을 더한 값이고, 중력 민감도 9를 더하면 24가 됩니다. 이 행렬들은 Propagator가 IMU 측정을 보정할 때 쓰입니다.

## 코드에서 보기

출처: OpenVINS `ov_msckf/src/state/State.cpp`의 생성자 (GPL-3.0). 같은 패턴이 반복되는 부분은 줄였고 주석은 한국어로 바꿨습니다.

```cpp
State::State(StateOptions &options) {
  _options = options;

  // IMU는 항상 0번 자리부터 들어간다 (오차 상태 15차원)
  int current_id = 0;
  _imu = std::make_shared<IMU>();
  _imu->set_local_id(current_id);
  _variables.push_back(_imu);
  current_id += _imu->size();

  // ... IMU 내부 파라미터: 옵션이 켜져 있으면 IMU 바로 뒤에 같은 방식으로 추가 ...

  // 보정 옵션이 켜진 변수만 상태에 넣고, 크기만큼 다음 자리를 민다
  _calib_dt_CAMtoIMU = std::make_shared<Vec>(1);
  if (_options.do_calib_camera_timeoffset) {
    _calib_dt_CAMtoIMU->set_local_id(current_id);
    _variables.push_back(_calib_dt_CAMtoIMU);
    current_id += _calib_dt_CAMtoIMU->size();
  }

  // ... 카메라마다 외부 파라미터(6)와 내부 파라미터(8)도 같은 방식 ...

  // 전체를 작은 값으로 채운 뒤, 보정 변수 블록에 사전 불확실성을 넣는다
  _Cov = std::pow(1e-3, 2) * Eigen::MatrixXd::Identity(current_id, current_id);
  // ... IMU 내부 파라미터 블록 ...
  if (_options.do_calib_camera_timeoffset) {
    _Cov(_calib_dt_CAMtoIMU->id(), _calib_dt_CAMtoIMU->id()) = std::pow(0.01, 2);
  }
  // ... 카메라 외부, 내부 파라미터 블록 ...
}
```

출처: OpenVINS `ov_msckf/src/state/State.h` (GPL-3.0). 주석은 한국어로 바꿨습니다.

```cpp
private:
  // StateHelper만 아래 멤버에 접근할 수 있다
  friend class StateHelper;

  /// 상태에 있는 모든 변수의 공분산
  Eigen::MatrixXd _Cov;

  /// 상태 변수 목록 (각 변수의 local_id가 공분산에서의 자리)
  std::vector<std::shared_ptr<ov_type::Type>> _variables;
```

## 정리

- 상태는 IMU(15), 보정 변수(옵션), 클론(6씩), SLAM 특징점(기본 3씩)으로 이루어지고, 변수가 추가된 순서가 곧 공분산의 행과 열 순서입니다.
- 공분산은 `StateHelper`만 다룰 수 있게 막아 두어, 변수를 넣고 빼는 일이 항상 공분산 갱신과 함께 일어납니다.
- 처음 공분산은 block diagonal이고, 보정 변수마다 물리 단위에 맞춘 사전 불확실성이 들어갑니다.
- IMU 블록의 초기값은 자리만 잡아 두는 값이고, 실제 값은 초기화가 끝난 뒤 들어갑니다.
