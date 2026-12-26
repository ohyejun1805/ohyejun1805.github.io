---
title: OpenVINS: VioManager 학습 해설
kind: 코드 해설
source: 학부연구생
project: 학부연구생 드론, VIO 연구
project_id: lab
group: OpenVINS 코드 읽기
order: 42
summary: VioManager.cpp에서 KLT 추적, 초기화, 상태 전파와 업데이트가 어떤 순서로 호출되는지 해설했습니다.
---
코드 참조 입구: ov_msckf/src/core/Viomanager.cpp

이 페이지의 추가 해설과 이미지는 그대로 유지합니다.

```cpp
#include "VioManager.h"

// ==============================================================================
// [부품 창고에서 필요한 도구 꺼내오기]
// 로봇을 조립하려면 부품이 필요하죠. 
// 카메라 영상에서 특징점(모서리 같은 뚜렷한 점)을 뽑아내는 도구(Feature), 
// 그 점들을 추적하는 알고리즘(Track), 그리고 수학적으로 내 위치를 계산하는 도구(Updater)들을 
// 이 파일로 싹 다 불러오는 과정입니다.
// ==============================================================================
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

// ==============================================================================
// 1. 매니저 출근 및 로봇 전원 켜기 (생성자: VioManager)
// 시스템이 처음 시작될 때 딱 한 번 실행되는 '준비 운동' 단계입니다.
// ==============================================================================
VioManager::VioManager(VioManagerOptions &params_) : thread_init_running(false), thread_init_success(false) {

  // [부팅 환영 메시지] 시스템이 켜졌다는 걸 화면에 멋지게 띄워줍니다.
  PRINT_DEBUG("=======================================\n");
  PRINT_DEBUG("OPENVINS ON-MANIFOLD EKF IS STARTING\n");
  PRINT_DEBUG("=======================================\n");

  // [사용자 설정 불러오기] 사용자가 미리 텍스트 파일 등에 적어둔 셋팅값(센서 노이즈 수준, 카메라 개수 등)을 로드합니다.
  this->params = params_;
  params.print_and_load_estimator();
  params.print_and_load_noise();
  params.print_and_load_state();
  params.print_and_load_trackers();

  // [두뇌 분할 작업] CPU 코어를 몇 개나 이 프로그램에 할당할지 정합니다. 
  // 영상 처리(OpenCV)는 계산량이 엄청나기 때문에 여러 개의 코어로 쪼개서 일하게 만듭니다.
  cv::setNumThreads(params.num_opencv_threads);
  cv::setRNGSeed(0);

  // [기억의 방 만들기] 로봇이 "현재 내 위치(x,y,z), 속도, 기울기"를 실시간으로 적어둘 빈 노트를 하나 만듭니다.
  state = std::make_shared<State>(params.state_options);

  // [달팽이관(IMU) 불량 교정하기] 
  // 스마트폰에도 있는 IMU(관성 센서)는 완벽하지 않습니다. 
  // 가만히 있어도 아주 미세하게 값이 튀거나(Bias), 축이 살짝 틀어져 있을 수 있습니다.
  // "이 센서는 원래 왼쪽으로 1도 정도 치우쳐서 측정되니까, 계산할 때 1도를 빼고 계산해!"라고 
  // 기계 고유의 오차값들을 시스템에 미리 입력해 주는 매우 중요한 캘리브레이션 과정입니다.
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

  // [시각과 촉각의 시간차 맞추기]
  // 눈(카메라)이 사진을 찰칵 찍는 순간과, 몸(IMU)이 흔들림을 느끼는 순간 사이에 미세한 시간 차이(Delay)가 존재합니다.
  // 이 딜레이를 맞춰주지 않으면 로봇이 멀미를 하게 됩니다. 그 시간 차이를 설정합니다.
  Eigen::VectorXd temp_camimu_dt;
  temp_camimu_dt.resize(1);
  temp_camimu_dt(0) = params.calib_camimu_dt;
  state->_calib_dt_CAMtoIMU->set_value(temp_camimu_dt);
  state->_calib_dt_CAMtoIMU->set_fej(temp_camimu_dt);

  // [눈(카메라) 렌즈 교정하기]
  // 카메라마다 렌즈가 볼록한 정도(왜곡)가 다르고, 로봇 몸체에 달려 있는 위치나 각도도 다릅니다.
  // 내비게이션이나 드론에 카메라가 1대일 수도, 2대(스테레오)일 수도 있으니 반복문(for)을 돌면서 각각의 렌즈 오차를 시스템에 알려줍니다.
  state->_cam_intrinsics_cameras = params.camera_intrinsics;
  for (int i = 0; i < state->_options.num_cameras; i++) {
    state->_cam_intrinsics.at(i)->set_value(params.camera_intrinsics.at(i)->get_value());
    state->_cam_intrinsics.at(i)->set_fej(params.camera_intrinsics.at(i)->get_value());
    state->_calib_IMUtoCAM.at(i)->set_value(params.camera_extrinsics.at(i));
    state->_calib_IMUtoCAM.at(i)->set_fej(params.camera_extrinsics.at(i));
  }

  // [연구용 타이머 및 기록장 준비]
  // 프로그램이 얼마나 훌륭하게, 또 얼마나 빨리 돌아가는지 연구자들이 분석할 수 있게 
  // 컴퓨터 폴더에 텍스트 파일(csv 등)을 새로 만들고 칼럼(표 머리글)을 작성해 둡니다.
  if (params.record_timing_information) {
    if (boost::filesystem::exists(params.record_timing_filepath)) {
      boost::filesystem::remove(params.record_timing_filepath);
      PRINT_INFO(YELLOW "[STATS]: found old file found, deleted...\n" RESET);
    }
    boost::filesystem::path p(params.record_timing_filepath);
    boost::filesystem::create_directories(p.parent_path());
    of_statistics.open(params.record_timing_filepath, std::ofstream::out | std::ofstream::app);
    of_statistics << "# timestamp (sec),tracking,propagation,msckf update,";
    if (state->_options.max_slam_features > 0) {
      of_statistics << "slam update,slam delayed,";
    }
    of_statistics << "re-tri & marg,total" << std::endl;
  }

  // [시각 세포(특징점 추출기) 깨우기]
  // 자율주행 알고리즘은 카메라 사진의 모든 픽셀을 보지 않습니다. 연산량이 폭발하니까요.
  // 대신 창틀의 뾰족한 모서리, 간판의 글씨 모서리 같이 '뚜렷한 점(Feature)'만 뽑아내서 그것만 쳐다봅니다.
  // KLT라는 알고리즘을 쓸지, 아니면 Descriptor라는 다른 방식을 쓸지 설정에 따라 추적 도구를 만듭니다.
  int init_max_features = std::floor((double)params.init_options.init_max_features / (double)params.state_options.num_cameras);
  if (params.use_klt) {
    trackFEATS = std::shared_ptr<TrackBase>(new TrackKLT(state->_cam_intrinsics_cameras, init_max_features,
// … (원문 코드 675줄 중 생략)
```

일단 KLT를 사용하는데, 이게 연산이 효율적이고, 주변 한 5*5 픽셀 차이를 읽어서 다음 프레임에 특정점을 tracking 하는 느낌임.

- track_image_and_update(cameraData, core에 있음) 흐름

1. 일단 카메라 데이터 유효한가 검증하는거임. id랑 사진 개수가 일치한가.
2. downsampling 고화질 이미지를 계속 track하면 너무 연산 속도가 느려지기 때문에 1/2로 size를 줄이는 과정
3. feed_new_camera, feature tracking 수행
4. ARUCO 추적 있으면 그거 실행시킴.
5. 정지 상태라고 판단되면 속도를 0으로 고정시켜버리는 과정
6. 초기화 되지 않았다면 초기화 시도
7. 마지막에 상태 예측propagate, 보정update 함수를 호출.

- do_feature_propagate_update

1. 상태 예측 및 clone 추가, 새로운 데이터가 아니면, error 발생.
2. MSCKF 특징점 및 SLAM 특징점 분리 및 관리, 어떤식으로 하냐면 최대 클론 버퍼 길이가 있고, 특징점이 뽑혀져있으니까, 제일 오래된 특징점들 중에서 가장 최근 프레임에 유실되어 있으면 지우는 과정을 좀 거치고, 최대 클론 버퍼 길이까지 추적된 max tracks 특징점들을 뽑아내서, slam 특징점들로 넘겨버리는거지.
3. 특징점 리스트 준비됐으니까 EKF 보정을 실시함. 벡터를 생성하는데, 이제 방금 유실된 특정점이 앞에 오고 길게 추적된게 뒤에 오게 함. 시야각 FOV에서 특징점이 고르게 분포해야됨. 그 다음 msckf updater로 넘김
4. visualization 특징점 set update하고 오래된 특징점 정리, 현재 추적 중인 특정점들을 상대로 재삼각측량함.
5. 불필요한것들은 한계화 marginalize하고 cleanup 정리함.

한계화를 왜하는거지? 에 대한 설명

[이미지: 한계화를 왜하는거지? 에 대한 설명 1]
[이미지: 한계화를 왜하는거지? 에 대한 설명 2]
[이미지: 한계화를 왜하는거지? 에 대한 설명 3]
