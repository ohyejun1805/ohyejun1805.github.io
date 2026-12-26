---
title: OpenVINS: State.cpp
kind: 코드 해설
source: 학부연구생
project: 학부연구생 드론, VIO 연구
project_id: lab
group: OpenVINS 코드 읽기
order: 44
summary: State 생성자에서 공분산 행렬 대각선에 들어가는 초기값을 변수별로 표로 정리했습니다.
---
```cpp
/*
 * (라이선스 생략)
 */

#include "State.h"

using namespace ov_core;
using namespace ov_type;
using namespace ov_msckf;

State::State(StateOptions &options) {

  // 1. 외부에서 전달받은 옵션(설정값)들을 내부 변수에 저장합니다.
  _options = options;

  // 2. 필수 뼈대: IMU 상태를 상태 벡터와 공분산 행렬에 가장 먼저 추가합니다.
  // current_id는 행렬 내에서 변수가 위치할 '인덱스(시작 번호)'를 추적합니다.
  int current_id = 0;
  _imu = std::make_shared<IMU>();
  _imu->set_local_id(current_id); // IMU는 무조건 0번 자리부터 시작!
  _variables.push_back(_imu);     // 추적할 변수 리스트에 등록
  current_id += _imu->size();     // IMU 크기(보통 15칸)만큼 인덱스를 뒤로 밀어줍니다.

  // 3. IMU 내부 오차(Intrinsics) 변수들의 메모리를 할당합니다.
  // 💡 참고(NOTE): 이 변수들은 공분산 행렬 내에서 반드시 기본 IMU 상태 바로 "옆"에 위치해야 합니다.
  // 💡 참고(NOTE): 왜냐하면 상태를 예측(Propagation)할 때, 이 변수들이 IMU 상태와 강하게 얽혀서(correlated) 같이 진화하기 때문입니다.
  _calib_imu_dw = std::make_shared<Vec>(6);
  _calib_imu_da = std::make_shared<Vec>(6);
  
  // 💡 여기서 아까 이야기했던 Kalibr / RPNG 파벌의 차이가 등장합니다!
  if (options.imu_model == StateOptions::ImuModel::KALIBR) {
    // Kalibr 모델: 행렬의 하삼각(lower triangular) 부분을 열(column) 기준으로 채웁니다.
    Eigen::Matrix<double, 6, 1> _imu_default = Eigen::Matrix<double, 6, 1>::Zero();
    _imu_default << 1.0, 0.0, 0.0, 1.0, 0.0, 1.0; // 스케일은 1.0, 축 틀어짐은 0.0으로 초기화
    _calib_imu_dw->set_value(_imu_default);
    _calib_imu_dw->set_fej(_imu_default); // FEJ (First-Estimate Jacobian)용 초기값 저장
    _calib_imu_da->set_value(_imu_default);
    _calib_imu_da->set_fej(_imu_default);
  } else {
    // RPNG 모델: 행렬의 상삼각(upper triangular) 부분을 열 기준으로 채웁니다.
    Eigen::Matrix<double, 6, 1> _imu_default = Eigen::Matrix<double, 6, 1>::Zero();
    _imu_default << 1.0, 0.0, 0.0, 1.0, 0.0, 1.0;
    _calib_imu_dw->set_value(_imu_default);
    _calib_imu_dw->set_fej(_imu_default);
    _calib_imu_da->set_value(_imu_default);
    _calib_imu_da->set_fej(_imu_default);
  }
  
  _calib_imu_tg = std::make_shared<Vec>(9);
  _calib_imu_GYROtoIMU = std::make_shared<JPLQuat>();
  _calib_imu_ACCtoIMU = std::make_shared<JPLQuat>();
  
  // 만약 옵션에서 "IMU 내부 오차 캘리브레이션 켜기"가 되어 있다면, 상태 리스트에 추가하고 자리를 배정합니다.
  if (options.do_calib_imu_intrinsics) {
    // 자이로스코프 오차 추가
    _calib_imu_dw->set_local_id(current_id);
    _variables.push_back(_calib_imu_dw);
    current_id += _calib_imu_dw->size();

    // 가속도계 오차 추가
    _calib_imu_da->set_local_id(current_id);
    _variables.push_back(_calib_imu_da);
    current_id += _calib_imu_da->size();

    // 중력 민감도 옵션이 켜져 있으면 추가
    if (options.do_calib_imu_g_sensitivity) {
      _calib_imu_tg->set_local_id(current_id);
      _variables.push_back(_calib_imu_tg);
      current_id += _calib_imu_tg->size();
    }

    // 모델에 따라 회전 틀어짐 보정 변수 추가
    if (options.imu_model == StateOptions::ImuModel::KALIBR) {
      _calib_imu_GYROtoIMU->set_local_id(current_id);
      _variables.push_back(_calib_imu_GYROtoIMU);
      current_id += _calib_imu_GYROtoIMU->size();
    } else {
      _calib_imu_ACCtoIMU->set_local_id(current_id);
      _variables.push_back(_calib_imu_ACCtoIMU);
      current_id += _calib_imu_ACCtoIMU->size();
    }
  }

  // 4. 카메라-IMU 간 시간 오차(Time offset) 변수 처리
  _calib_dt_CAMtoIMU = std::make_shared<Vec>(1);
  if (_options.do_calib_camera_timeoffset) {
    _calib_dt_CAMtoIMU->set_local_id(current_id);
    _variables.push_back(_calib_dt_CAMtoIMU);
    current_id += _calib_dt_CAMtoIMU->size();
  }

  // 5. 사용 중인 모든 카메라(스테레오면 2개, 다중이면 그 이상)를 돌면서 변수 할당
  for (int i = 0; i < _options.num_cameras; i++) {

    // 카메라 위치/자세(Extrinsics) 공간 할당
    auto pose = std::make_shared<PoseJPL>();
    // 카메라 내부 파라미터(Intrinsics - 초점거리, 왜곡 등 8칸) 공간 할당
    auto intrin = std::make_shared<Vec>(8);

    // 카메라 ID(i)와 묶어서 맵에 저장
    _calib_IMUtoCAM.insert({i, pose});
    _cam_intrinsics.insert({i, intrin});

    // 캘리브레이션 옵션이 켜져 있으면 상태 행렬 좌석(current_id) 배정
    if (_options.do_calib_camera_pose) {
      pose->set_local_id(current_id);
      _variables.push_back(pose);
      current_id += pose->size();
    }
    if (_options.do_calib_camera_intrinsics) {
      intrin->set_local_id(current_id);
      _variables.push_back(intrin);
      current_id += intrin->size();
    }
  }

  // ==============================================================================
  // 💡 공분산 행렬 (Covariance Matrix) 초기화 및 사전 지식(Prior) 주입
  // ==============================================================================

// … (원문 코드 164줄 중 생략)
```

상태 행렬 정리

[이미지: 상태 행렬 정리 1]
[이미지: 상태 행렬 정리 2]
\_COV 값 대입하면

| **행렬 좌표 (대각선)** | **할당된 변수명** | **대각선에 들어가는 실제 값** | **물리적 의미** |
|---|---|---|---|
| **(1,1) ~ (15,15)** | `_imu` | **0.000001** | 로봇의 초기 위치, 속도, 자세에 대한 강한 확신 |
| **(16,16) ~ (21,21)** | `_calib_imu_dw` | **0.000025** | 자이로스코프 스케일 및 축 틀어짐 오차 허용치 |
| **(22,22) ~ (27,27)** | `_calib_imu_da` | **0.000064** | 가속도계 스케일 및 축 틀어짐 오차 허용치 (더 큼) |
| **(28,28) ~ (36,36)** | `_calib_imu_tg` | **0.000025** | 자이로스코프의 중력 민감도 오차 허용치 |
| **(37,37) ~ (39,39)** | `_calib_imu_GYROtoIMU` | **0.000025** | IMU 칩 내부의 미세한 회전 틀어짐 오차 |
| **(40,40)** | `_calib_dt_CAMtoIMU` | **0.0001** | 카메라와 IMU 사이의 통신 지연시간 오차 (초 단위) |
| **(41,41) ~ (43,43)** | `_calib_IMUtoCAM` (회전) | **0.000025** | 카메라를 드론에 달 때 발생한 장착 각도 오차 |
| **(44,44) ~ (46,46)** | `_calib_IMUtoCAM` (이동) | **0.000225** | 카메라를 드론에 달 때 발생한 장착 거리 오차 (미터 단위) |
| **(47,47) ~ (50,50)** | `_cam_intrinsics` (초점) | **1.0** | 렌즈 중심점 및 초점거리 오차 (픽셀 단위) |
| **(51,51) ~ (54,54)** | `_cam_intrinsics` (왜곡) | **0.000025** | 렌즈의 오목/볼록 왜곡 계수 오차 |
