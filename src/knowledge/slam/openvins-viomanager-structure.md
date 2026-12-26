---
title: OpenVINS: VioManager 코드 구조
kind: 강의, 학습 묶음
source: 학부연구생
project: 학부연구생 드론, VIO 연구
project_id: lab
group: OpenVINS 코드 읽기
order: 41
summary: VioManager.h와 VioManager.cpp를 열어 OpenVINS 추정기가 IMU와 영상을 받아 처리하는 흐름을 따라간 코드 노트입니다.
---
## open_vins

1. VioManager.h

   ov_msckf/src/core/VioManager.h

2. VioManager.cpp

   ov_msckf/src/core/Viomanager.cpp

## ov_msckf/src/core/VioManager.h

```cpp
/*
 * OpenVINS: An Open Platform for Visual-Inertial Research
 * (저작권 및 라이선스 정보 생략)
 */

#ifndef OV_MSCKF_VIOMANAGER_H
#define OV_MSCKF_VIOMANAGER_H

#include <Eigen/StdVector>
#include <algorithm>
#include <atomic>
#include <boost/filesystem.hpp>
#include <fstream>
#include <memory>
#include <mutex>
#include <string>

#include "VioManagerOptions.h"

namespace ov_core {
struct ImuData;
struct CameraData;
class TrackBase;
class FeatureInitializer;
} // namespace ov_core
namespace ov_init {
class InertialInitializer;
} // namespace ov_init

namespace ov_msckf {

class State;
class StateHelper;
class UpdaterMSCKF;
class UpdaterSLAM;
class UpdaterZeroVelocity;
class Propagator;

/**
 * @brief 전체 시스템을 관리하는 핵심(Core) 클래스입니다.
 *
 * 이 클래스는 MSCKF 알고리즘이 동작하는 데 필요한 State(상태)와 기타 알고리즘 객체들을 포함합니다.
 * 센서 측정값(IMU, 카메라 데이터)을 이 클래스에 입력(feed)하면, 각 데이터 처리를 담당하는 알고리즘으로 전달됩니다.
 * 만약 예측(propagate)하거나 보정(update)해야 할 측정값이 들어오면, 이 클래스가 State 객체를 호출하여 해당 작업을 수행하게 합니다.
 */
class VioManager {

public:
  /**
   * @brief 기본 생성자. 모든 설정 변수(configuration variables)를 불러옵니다.
   * @param params_ ROS 파라미터 서버나 명령줄(CMDLINE)에서 불러온 파라미터들
   */
  VioManager(VioManagerOptions &params_);

  /**
   * @brief 관성(Inertial, IMU) 데이터를 입력받는 함수
   * @param message 타임스탬프(시간 정보)와 IMU 정보(가속도, 각속도)가 포함된 구조체
   */
  void feed_measurement_imu(const ov_core::ImuData &message);

  /**
   * @brief 카메라 측정값(이미지)을 입력받는 함수
   * @param message 타임스탬프, 이미지들, 그리고 카메라 ID 정보가 포함된 구조체
   */
  void feed_measurement_camera(const ov_core::CameraData &message) { track_image_and_update(message); }

  /**
   * @brief 동기화된 가상(simulated) 카메라 데이터를 입력받는 함수 (시뮬레이션 환경용)
   * @param timestamp 이미지가 수집된 시간
   * @param camids 가상 측정값이 있는 카메라 ID 목록
   * @param feats 가상의 u, v(이미지 픽셀 좌표) 측정값 원본 데이터
   */
  void feed_measurement_simulation(double timestamp, const std::vector<int> &camids,
                                   const std::vector<std::vector<std::pair<size_t, Eigen::VectorXf>>> &feats);

  /**
   * @brief (주어진 Ground Truth 상태를 이용하여) IMU State를 초기화하는 함수.
   * @param imustate MSCKF 순서로 정렬된 State 벡터: [시간(sec), 회전 쿼터니언(q_GtoI), 위치(p_IinG), 속도(v_IinG), 자이로 바이어스(b_gyro), 가속도계 바이어스(b_accel)]
   */
  void initialize_with_gt(Eigen::Matrix<double, 17, 1> imustate);

  /// 시스템(VIO)이 초기화되었는지 여부를 반환합니다.
  bool initialized() { return is_initialized_vio && timelastupdate != -1; }

  /// 시스템이 초기화된 시점의 타임스탬프를 반환합니다.
  double initialized_time() { return startup_time; }

  /// 현재 시스템의 설정 파라미터(Options)에 접근하는 함수
  VioManagerOptions get_params() { return params; }

  /// 현재 상태(State) 객체에 접근하는 함수
  std::shared_ptr<State> get_state() { return state; }

  /// 현재 예측기(Propagator) 객체에 접근하는 함수
  std::shared_ptr<Propagator> get_propagator() { return propagator; }

  /// 현재 추적 중인 특징점들을 시각화하기 좋은 이미지(cv::Mat) 형태로 반환합니다.
  cv::Mat get_historical_viz_image();

  /// 글로벌 좌표계(Global frame) 기준 3D SLAM 특징점들을 반환합니다.
  std::vector<Eigen::Vector3d> get_features_SLAM();

  /// 글로벌 좌표계(Global frame) 기준 3D ARUCO 마커 특징점들을 반환합니다.
  std::vector<Eigen::Vector3d> get_features_ARUCO();

  /// 마지막 보정(Update) 단계에서 사용된 '좋은(유효한) 3D 특징점'들을 글로벌 좌표계 기준으로 반환합니다.
  std::vector<Eigen::Vector3d> get_good_features_MSCKF() { return good_features_MSCKF; }

  /// 현재 활성화된(추적 중인) 특징점들을 이미지 위에 투영(Projection)할 때 사용할 이미지를 반환합니다.
  void get_active_image(double &timestamp, cv::Mat &image) {
    timestamp = active_tracks_time;
    image = active_image;
  }

  /// 현재 프레임에서 활발하게 추적 중인 특징점 정보(글로벌 위치 및 이미지 좌표)를 반환합니다.
  void get_active_tracks(double &timestamp, std::unordered_map<size_t, Eigen::Vector3d> &feat_posinG,
                         std::unordered_map<size_t, Eigen::Vector3d> &feat_tracks_uvd) {
    timestamp = active_tracks_time;
    feat_posinG = active_tracks_posinG;
    feat_tracks_uvd = active_tracks_uvd;
// … (원문 코드 232줄 중 생략)
```

VioManager 클래스 지정.

MSCKF Algorithm이 동작하는데 필요한 state와 기타 알고리즘 객체를 포함함.

IMU, 카메라 데이터를 클래스에 feed, 데이터를 처리하는 알고리즘에 전달함.

propagate(예측)하거나 update 할 측정값이 들어오면 class에서 state 객체를 호출 후 수행

## ov_msckf/src/core/Viomanager.cpp

학습 흐름과 추가 해설: OpenVINS VioManager.cpp — 학습 해설

```cpp
/*
 * OpenVINS: An Open Platform for Visual-Inertial Research
 * Copyright (C) 2018-2023 Patrick Geneva
 * Copyright (C) 2018-2023 Guoquan Huang
 * Copyright (C) 2018-2023 OpenVINS Contributors
 * Copyright (C) 2018-2019 Kevin Eckenhoff
 *
 * 이 프로그램은 자유 소프트웨어입니다: 자유 소프트웨어 재단에서 발행한
 * GNU 일반 공중 사용 허가서(GPL) 버전 3 또는 그 이후 버전의 조항에 따라
 * 재배포하거나 수정할 수 있습니다.
 */

#include "VioManager.h"

#include "feat/Feature.h"
#include "feat/FeatureDatabase.h"
#include "feat/FeatureInitializer.h"
#include "track/TrackAruco.h"
#include "track/TrackDescriptor.h"
#include "track/TrackKLT.h"
#include "track/TrackSIM.h"
#include "types/Landmark.h"
#include "types/LandmarkRepresentation.h"
#include "utils/opencv_lambda_body.h"
#include "utils/print.h"
#include "utils/sensor_data.h"

#include "init/InertialInitializer.h"

#include "state/Propagator.h"
#include "state/State.h"
#include "state/StateHelper.h"
#include "update/UpdaterMSCKF.h"
#include "update/UpdaterSLAM.h"
#include "update/UpdaterZeroVelocity.h"

using namespace ov_core;
using namespace ov_type;
using namespace ov_msckf;

VioManager::VioManager(VioManagerOptions &params_) : thread_init_running(false), thread_init_success(false) {

  // 시작 메시지 출력
  PRINT_DEBUG("=======================================\n");
  PRINT_DEBUG("OPENVINS ON-MANIFOLD EKF IS STARTING\n");
  PRINT_DEBUG("=======================================\n");

  // 설정 파라미터 로드 및 디버그 메시지 출력
  this->params = params_;
  params.print_and_load_estimator();
  params.print_and_load_noise();
  params.print_and_load_state();
  params.print_and_load_trackers();

  // 우리가 사용할 OpenCV 스레드 개수를 전역적으로 설정합니다.
  // -1로 설정하면 시스템 기본 스레딩(보통 CPU 코어 수)으로 초기화됩니다.
  cv::setNumThreads(params.num_opencv_threads);
  cv::setRNGSeed(0); // 난수 생성기 시드 고정 (결과의 재현성을 위해)

  // 상태(State) 객체를 생성합니다!!
  // [추가 설명]: 로봇의 현재 위치, 쿼터니언 자세, 속도, 센서 바이어스 등을 담는 VIO의 핵심 데이터 구조입니다.
  state = std::make_shared<State>(params.state_options);

  // IMU 내부 파라미터(Intrinsics)를 설정합니다.
  // 가속도계/자이로스코프의 축 틀어짐(misalignment)이나 스케일 팩터 등을 상태 벡터에 넣고 최적화하기 위한 초기 설정입니다.
  // 'fej(First-Estimate Jacobian)'는 필터의 일관성을 유지하기 위해 처음 추정된 값을 고정해두는 MSCKF의 중요한 기법입니다.
  state->_calib_imu_dw->set_value(params.vec_dw);
  state->_calib_imu_dw->set_fej(params.vec_dw);
  state->_calib_imu_da->set_value(params.vec_da);
  state->_calib_imu_da->set_fej(params.vec_da);
  state->_calib_imu_tg->set_value(params.vec_tg);
  state->_calib_imu_tg->set_fej(params.vec_tg);
  state->_calib_imu_GYROtoIMU->set_value(params.q_GYROtoIMU);
  state->_calib_imu_GYROtoIMU->set_fej(params.q_GYROtoIMU);
  state->_calib_imu_ACCtoIMU->set_value(params.q_ACCtoIMU);
  state->_calib_imu_ACCtoIMU->set_fej(params.q_ACCtoIMU);

  // 카메라와 IMU 사이의 시간 지연(Time offset) 설정
  // 하드웨어적으로 카메라 셔터가 터진 시간과 IMU 데이터가 들어온 시간이 미세하게 다를 수 있어 이 시간차(dt)도 추정합니다.
  Eigen::VectorXd temp_camimu_dt;
  temp_camimu_dt.resize(1);
  temp_camimu_dt(0) = params.calib_camimu_dt;
  state->_calib_dt_CAMtoIMU->set_value(temp_camimu_dt);
  state->_calib_dt_CAMtoIMU->set_fej(temp_camimu_dt);

  // 루프를 돌며 각각의 카메라 파라미터를 로드합니다. (다중/스테레오 카메라 지원을 위함)
  state->_cam_intrinsics_cameras = params.camera_intrinsics;
  for (int i = 0; i < state->_options.num_cameras; i++) {
    state->_cam_intrinsics.at(i)->set_value(params.camera_intrinsics.at(i)->get_value());
    state->_cam_intrinsics.at(i)->set_fej(params.camera_intrinsics.at(i)->get_value());
    state->_calib_IMUtoCAM.at(i)->set_value(params.camera_extrinsics.at(i)); // IMU와 카메라 간의 외형 파라미터 (Pose)
    state->_calib_IMUtoCAM.at(i)->set_fej(params.camera_extrinsics.at(i));
  }

  // 타이밍 등 통계 정보를 기록하기로 설정했다면, 파일을 엽니다.
  if (params.record_timing_information) {
    // 파일이 이미 존재하면 삭제합니다.
    if (boost::filesystem::exists(params.record_timing_filepath)) {
      boost::filesystem::remove(params.record_timing_filepath);
      PRINT_INFO(YELLOW "[STATS]: found old file found, deleted...\n" RESET);
    }
    // 파일을 생성할 디렉토리를 만듭니다.
    boost::filesystem::path p(params.record_timing_filepath);
    boost::filesystem::create_directories(p.parent_path());
    // 통계 파일을 엽니다!
    of_statistics.open(params.record_timing_filepath, std::ofstream::out | std::ofstream::app);
    // 헤더(컬럼명) 정보를 파일에 작성합니다.
    of_statistics << "# timestamp (sec),tracking,propagation,msckf update,";
    if (state->_options.max_slam_features > 0) {
      of_statistics << "slam update,slam delayed,";
    }
    of_statistics << "re-tri & marg,total" << std::endl;
  }

  // 특징점 추출기(Feature extractor)를 만듭니다.
  // 참고(NOTE): 시스템이 초기화된 후에는 추적할 전체 특징점 수를 늘릴 것입니다.
  // 참고(NOTE): 전체 특징점 개수를 모든 카메라에 균일하게 분배합니다.
  int init_max_features = std::floor((double)params.init_options.init_max_features / (double)params.state_options.num_cameras);
  if (params.use_klt) {
    // KLT(Optical Flow) 방식의 추적기 생성
// … (원문 코드 712줄 중 생략)
```

함수 선언되어 있는 cpp

- feed_measurement_imu 함수

imu 데이터 중 제일 최근 데이터인지 확인,

propagator에 전달,

initializer에 초기화 안되어 있으면 전달.

ZUPT라고 내가 정지해 있는지 보정해주는 보정기에 전달.

- feed_measurement_simulation 함수

시간측정 시작,

내가 받은 이미지를 가상 환경으로 점들만 빼서 보내주는것임.

시스템 에러가 나지 않도록 빈 이미지 파일을 만들어 EKF에 넘겨줌.

rT1, rT2는 real-time 계산하는 역할

- track_image_and_update

cv::Mat으로 downsampling 표시되어있으면 하는거임. 너무 고화질 이미지 있으면 연산량 터지니까 downsample

특징점 찾아서 추적함.

영속도 보정 성공하면 이전 imu 다 삭제하고 return시킴.

초기화 안됐으면 초기화 시도,

- do_feature_propagate_update
