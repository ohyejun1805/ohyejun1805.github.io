---
title: OpenVINS: Propagator.h
kind: 코드 해설
source: 학부연구생
project: 학부연구생 드론, VIO 연구
project_id: lab
group: OpenVINS 코드 읽기
order: 45
summary: IMU 측정으로 상태의 평균과 공분산을 전파하는 Propagator 클래스를 함수별로 정리했습니다.
---
```cpp
/*
 * OpenVINS: An Open Platform for Visual-Inertial Research
 * Copyright (C) 2018-2023 Patrick Geneva
 * Copyright (C) 2018-2023 Guoquan Huang
 * Copyright (C) 2018-2023 OpenVINS Contributors
 * Copyright (C) 2018-2019 Kevin Eckenhoff
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <https://www.gnu.org/licenses/>.
 */

 #ifndef OV_MSCKF_STATE_PROPAGATOR_H
 #define OV_MSCKF_STATE_PROPAGATOR_H
 
 #include <atomic>
 #include <memory>
 #include <mutex>
 
 #include "utils/sensor_data.h"
 
 #include "utils/NoiseManager.h"
 
 namespace ov_msckf {
 
 class State;
 
 /**
  * @brief IMU 측정값을 사용하여 상태(state)의 공분산(covariance)과 평균(mean) 전파(propagation)를 수행합니다.
  *
  * 먼저 전파에 필요한 측정값이 무엇인지 선택합니다.
  * 그런 다음 각 단계에서 상태 천이 행렬(state transition matrix)을 계산하고 상태와 공분산을 업데이트합니다.
  * 유도 과정에 대한 자세한 방정식은 @ref propagation 페이지를 참조하세요.
  */
 class Propagator {
 public:
   /**
    * @brief 기본 생성자
    * @param noises IMU 노이즈 특성 (연속 시간 기준)
    * @param gravity_mag 시스템의 전역 중력 크기 (일반적으로 9.81)
    */
   Propagator(NoiseManager noises, double gravity_mag) : _noises(noises), cache_imu_valid(false) {
     _noises.sigma_w_2 = std::pow(_noises.sigma_w, 2);
     //pow는 sigma_w,2 면 제곱하라는 뜻, 얘는 자이로스코프 화이트 노이즈
     _noises.sigma_a_2 = std::pow(_noises.sigma_a, 2);
     //표준편차니까 제곱해서 분산 구하는 거임. 얘는 가속도계 노이즈
     _noises.sigma_wb_2 = std::pow(_noises.sigma_wb, 2);//자이로스코프 바이어스 노이즈
     _noises.sigma_ab_2 = std::pow(_noises.sigma_ab, 2);//가속도계 바이어스 노이즈
     last_prop_time_offset = 0.0;
     _gravity << 0.0, 0.0, gravity_mag;
   }
 
   /**
    * @brief 들어오는 관성(IMU) 측정값을 저장합니다.
    * @param message 타임스탬프와 관성 정보가 포함된 메시지
    * @param oldest_time 이 시간 이전의 측정값은 폐기할 수 있는 기준 시간 (IMU 클록 기준)
    */
   void feed_imu(const ov_core::ImuData &message, double oldest_time = -1) {
 
     // 벡터에 측정값 추가
     std::lock_guard<std::mutex> lck(imu_data_mtx);
     imu_data.emplace_back(message);
 
     // 오래된 측정값 정리
     // std::cout << "PROP: imu_data.size() " << imu_data.size() << std::endl;
     clean_old_imu_measurements(oldest_time - 0.10);
   }
 
   /**
    * @brief 주어진 측정 시간보다 오래된 모든 IMU 측정값을 제거합니다.
    * @param oldest_time 이 시간 이전의 측정값은 폐기할 수 있는 기준 시간 (IMU 클록 기준)
    */
   void clean_old_imu_measurements(double oldest_time) {
     if (oldest_time < 0)
       return;
     auto it0 = imu_data.begin();
     while (it0 != imu_data.end()) {
       if (it0->timestamp < oldest_time) {
         it0 = imu_data.erase(it0);
       } else {
         it0++;
       }
     }
   }
 
   /**
    * @brief 빠른 전파(fast propagation)에 사용되는 캐시를 무효화합니다.
    */
   void invalidate_cache() { cache_imu_valid = false; }
 
   /**
    * @brief 주어진 타임스탬프까지 상태(state)를 전파(propagate)한 다음 복제(clone)합니다.
    *
    * 먼저 *현재* 상태의 시간과 상태를 이동시키고자 하는 새로운 시간 사이에 발생한
    * 모든 IMU 측정값을 수집합니다.
    * 만약 IMU 측정값이 없다면 미래로 외삽(extrapolate)을 시도합니다.
    * 동역학을 사용하여 평균과 공분산을 전파한 후,
    * 현재의 IMU 자세(pose)를 상태(state) 내에 새로운 복제본(clone)으로 만듭니다.
    *
    * @param state 상태(State) 객체를 가리키는 포인터
    * @param timestamp 전파 및 복제를 수행할 목표 시간 (카메라 클록 프레임 기준)
    */
   void propagate_and_clone(std::shared_ptr<State> state, double timestamp);
 
   /**
    * @brief 주어진 타임스탬프에서 상태와 그 공분산이 어떻게 될지 계산하여 가져옵니다.
    *
    * 이 함수는 실제로 상태를 업데이트(전파)하지 않고도 "미래"의 상태가 어떨지 알아내는 데 사용할 수 있습니다.
    * 현재 IMU 상태와 그 공분산 행렬의 복제본을 전파합니다.
    * 업데이트 주기 사이에 고주파수(high frequency) 자세 추정치를 제공하기 위해 주로 사용됩니다.
    *
// … (원문 코드 406줄 중 생략)
```

propagator, imu 측정값을 사용해 state의 covariance와 평균 전파를 구함.

1. 기본 생성자, 노이즈나 중력 크기 저장.
2. feed_imu

   들어오는 imu 측정값 저장, 후 clean_old_imu_measurements로

3. clean_old_imu_measurements

   주어진 측정 시간보다 오래된 imu 측정값 제거.

4. invalidate_cache
5. propagate_and_clone

   주어진 타임스탬프까지 상태를 propagate하고 clone복제함.

6. fast_state_propagate

   미래 타임스탬프에서의 상태와 공분산 예측하기만함.

7. select_imu_readings

   선형 보간 하는거지. imu 데이터가 빨리 들어오긴 하지만, 연속적으로 들어오는건 절대 아니기에, 두 imu값 imu1,imu2 사이의 timestamp에서의 imu값을 추정하기 위해 선형, 일직선으로 보정하는 작업.

8. compute_H_Dw

   Dw , 자이로스코프 노이즈/ 바이어스 관련 자코비안 계산

   오차를 정의하지 않으면 드론은 drift가 누적되면서 우주로 가버림.

9. compute_H_Da

   Da, 가속도계 노이즈, 바이어스 관련 자코비안 계산

10. compute_H_Tg

    Tg, 중력 민감도 관련 자코비안

11. predict_and_compute

    EKF 예측하고, 계산하는것.

    state, 구간 시작점과 끝점 imu 측정값 data_minus, data_plus,

    F는 구간에 대한 상태 천이 행렬, Qd는 구간에 대한 이산 시간 노이즈 공분산

12. predict_mean_discrete

    그냥 순수하게 일정 시간동안 가속도와 각속도가 일정하게 유지되었다고 치고 새로운 imu 자세 위치 속도를 계산하는것.

13. predict_mean_rk4

    이거는 discrete 이산적으로 구한 것이 아닌, 좀 더 곡선적인 형태로 정교하게 계산하는 방식.

    처음지점, 중간지점 2지점, 끝지점 이렇게 총 4지점에서의 기울기를 구해서 반영하는 방식임.
