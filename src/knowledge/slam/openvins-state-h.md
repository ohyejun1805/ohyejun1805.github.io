---
title: OpenVINS: State.h
kind: 코드 해설
source: 학부연구생
project: 학부연구생 드론, VIO 연구
project_id: lab
group: OpenVINS 코드 읽기
order: 43
summary: MSCKF 상태 벡터(IMU 자세, 속도, 바이어스, 카메라 클론)를 담는 State 클래스 선언을 정리했습니다.
---
```cpp
/*
 * OpenVINS: An Open Platform for Visual-Inertial Research
 * Copyright (C) 2018-2023 Patrick Geneva
 * Copyright (C) 2018-2023 Guoquan Huang
 * Copyright (C) 2018-2023 OpenVINS Contributors
 * Copyright (C) 2018-2019 Kevin Eckenhoff
 * * (라이선스 전문 생략 - GNU General Public License v3.0)
 */

#ifndef OV_MSCKF_STATE_H
#define OV_MSCKF_STATE_H

#include <map>
#include <memory>
#include <mutex>
#include <unordered_map>
#include <vector>

#include "StateOptions.h"
#include "cam/CamBase.h"
#include "types/IMU.h"
#include "types/Landmark.h"
#include "types/PoseJPL.h"
#include "types/Type.h"
#include "types/Vec.h"

namespace ov_msckf {

/**
 * @brief 필터의 상태(State)를 정의하는 클래스
 *
 * 이 상태 객체는 칼만 필터를 위한 '모든 현재 추정값'을 가지고 있습니다.
 * 이 시스템은 MSCKF(Multi-State Constraint Kalman Filter)를 모델로 삼고 있기 때문에,
 * 과거 카메라 위치들을 기억하는 '클론(Clones)의 슬라이딩 윈도우'를 가집니다.
 * * 추가로, 비행 중에 스스로 오차를 잡는 '온라인 캘리브레이션' 파라미터와
 * 영구적으로 맵에 남기는 'SLAM 특징점' 파라미터도 함께 관리합니다.
 * 시스템의 핵심인 공분산(Covariance) 행렬도 여기에 있으며, 이 행렬은 반드시 StateHelper 클래스를 통해서만 조작해야 합니다.
 */
class State {

public:
  /**
   * @brief 기본 생성자 (변수들을 기본값으로 초기화합니다)
   * @param options_ 필터 옵션들이 담긴 구조체
   */
  State(StateOptions &options_);

  ~State() {}

  /**
   * @brief 다음번 업데이트 때 '한계화(Marginalize, 삭제 전 정보 압축)'할 타임스탬프를 반환합니다.
   * * [💡 추가 설명] 현재 슬라이딩 윈도우 방식을 쓰고 있으므로, 윈도우 내에서 
   * '가장 오래된 클론'의 시간을 찾아냅니다. 만약 키프레임 방식을 쓴다면 특정 기준에 따라 다른 클론을 한계화할 수도 있습니다.
   * * @return 한계화될 클론의 시간(timestep)
   */
  double margtimestep() {
    std::lock_guard<std::mutex> lock(_mutex_state);
    double time = INFINITY;
    for (const auto &clone_imu : _clones_IMU) {
      if (clone_imu.first < time) {
        time = clone_imu.first;
      }
    }
    return time;
  }

  /**
   * @brief 현재 공분산(Covariance) 행렬의 최대 크기를 계산합니다.
   * @return 현재 공분산 행렬의 크기 (N x N 이라면 N 반환)
   */
  int max_covariance_size() { return (int)_Cov.rows(); }

  /**
   * @brief 자이로스코프와 가속도계의 내부 오차 행렬 (스케일 불완전성 및 축 틀어짐)
   *
   * [💡 추가 설명] 싸구려 IMU 센서는 x, y, z축이 완벽한 90도가 아니거나 스케일이 미세하게 다릅니다.
   * 이를 수학적으로 교정하기 위한 행렬입니다.
   * Kalibr 모델을 쓰면 행렬의 하삼각(lower triangular) 부분을,
   * RPNG 모델을 쓰면 행렬의 상삼각(upper triangular) 부분을 사용합니다.
   *
   * @return 현재 IMU 자이로/가속도 내부 오차를 반영한 3x3 행렬
   */
  static Eigen::Matrix3d Dm(StateOptions::ImuModel imu_model, const Eigen::MatrixXd &vec) {
    assert(vec.rows() == 6);
    assert(vec.cols() == 1);
    Eigen::Matrix3d D_matrix = Eigen::Matrix3d::Identity();
    if (imu_model == StateOptions::ImuModel::KALIBR) {
      D_matrix << vec(0), 0, 0, vec(1), vec(3), 0, vec(2), vec(4), vec(5);
    } else {
      D_matrix << vec(0), vec(1), vec(3), 0, vec(2), vec(4), 0, 0, vec(5);
    }
    return D_matrix;
  }

  /**
   * @brief 자이로스코프의 중력 민감도(Gravity sensitivity)
   *
   * [💡 추가 설명] 드론이 급가속을 하면 가속도계뿐만 아니라 자이로스코프 센서도 
   * 물리적으로 휘어지면서 가짜 회전값을 뱉어냅니다. 이를 보정하기 위한 3x3 행렬입니다.
   *
   * @return 현재 중력 민감도를 반영한 3x3 행렬
   */
  static Eigen::Matrix3d Tg(const Eigen::MatrixXd &vec) {
    assert(vec.rows() == 9);
    assert(vec.cols() == 1);
    Eigen::Matrix3d Tg = Eigen::Matrix3d::Zero();
    Tg << vec(0), vec(3), vec(6), vec(1), vec(4), vec(7), vec(2), vec(5), vec(8);
    return Tg;
  }

  /**
   * @brief IMU 내부 캘리브레이션을 위한 에러 상태(Error state)의 크기를 계산합니다.
   *
   * [💡 추가 설명] 우리가 센서 오차를 실시간으로 추정할지 말지 옵션에 따라 칼만 필터의 행렬 크기가 달라집니다.
   * 내부 오차(intrinsics)를 추정하면 15칸 추가, 중력 민감도까지 추정하면 9칸 더 추가됩니다.
   *
   * @return 에러 상태 벡터에 추가될 크기
   */
  int imu_intrinsic_size() const {
    int sz = 0;
// … (원문 코드 204줄 중 생략)
```

상태변수들 모아져 있음.

class state 안에

1. 생성자 소멸자 당연히 있고
2. 한계화할 때 제일 오래된 clone time 리턴하는 timestamp 리턴함수 하나 있고,
3. 공분산 행렬 크기 계산하는 함수
4. 자이로스코프와 가속도계 내부 오차 행렬 imu 센서가 얼마나 틀어져있는 상태행렬을 저장하는 Dm
5. 자이로스코프가 중력에 얼마나 민감한지를 저장하는 3*3 상태행렬 Tg
6. IMU 내부 캘리브레이션을 위한 error state의 크기를 계산하는 sz, 내부 intrinsics 오차를 추정하면 15칸 추가, 중력 민감도 까지 하면 9칸 더 추가

핵심 상태 변수들

1. imu 상태,
2. 카메라 찍힌 시간과 pose를 짝지어둔 imu 값, msckf의 핵심, sliding window
3. slam 특징점들

온라인 캘리브레이션 변수들

1. imu와 카메라 사이의 시간 오차
2. 각 카메라의 외부 캘리브레이션
3. 카메라 내부 파라미터를 다루는 카메라 객체
4. 자이로스코프 imu 내부 오차
5. 가속도계 imu 내부 오차
6. 중력 민감도 bias
7. 자이로스코프, 가속도계 서로의 회전 틀어짐.

\_Cov는 현재 추정 중인 모든 변수들의 오차와 상관관계를 담고 있는 거대한 행렬
