---
title: PX4 uORB와 ROS 2 Offboard 제어
kind: 강의, 학습 묶음
source: 학부연구생
project: 학부연구생 드론, VIO 연구
project_id: lab
group: 
order: 30
summary: PX4 내부 메시지 uORB 구조와, 기체 밖 컴퓨터에서 ROS 2로 드론을 제어하는 Offboard 모드를 PX4 문서와 함께 정리했습니다.
---
> 일부 설명은 [PX4 사용자 가이드](https://docs.px4.io/main/en/flight_modes/offboard.html)(CC BY 4.0)를 옮겨 적고 덧붙인 것입니다.

## PX4 - uORB

9. Offboard 모드

10. ROS2 Offboard 제어 기본 예제 C++

## 9. Offboard 모드

FC 바깥에서 FC를 제어한다 해서 offboard모드이다.  안에 있으면 onboard

- FC를 제어한다? 무슨 뜻일까?

드론을 제어한다는 것은 자세, 위치, 속도를 제어한다는 뜻임

이 3가지를 묶어서 set point라고 함. 설정점.

이 3가지 중 조종기에서 할 수 있는 건 자세뿐임. 앞으로 기울어지게 하고, 뒤로 기울어지게 하고,  yaw, pitch, roll 자세 제어밖에 못함.

PX4에서는 외부 컨트롤러가 지원되는 ROS2 OffboardControlMode 메시지를 연속으로 보내줘야됨. ( 적어도 2Hz보다 큰 속도로 수신되어야 함.)

[이미지: ROS2 OffboardControlMode]
오프보드 모드는 위치, 속도, 가속도, 자세, 자세 속도 또는 추력/토크 설정점을 설정하여 차량 이동 및 자세를 제어하는 데 사용됩니다.

ROS2 사용할 때 외부 소스가 살아있다는 증거를 OffboardControlMode 메시지 스트림을 통해서도 전달받지만, 실제 set point는 TrajectorySetpoint와 같은 설정점 uORB 항목 중 하나에 게시하여 제공됨.

이 경우, 위치를 유지하려면 차량이 OffboardControlMode 스트림도 수신하고, TrajectorySetpoint 메시지도 필요함.

필드는 우선순위가 있음. position → velocity → acceleration → attitude → body_rate → thrust and torque → direct motors and servos

예를 들어 `acceleration`필드가 0이 아닌 첫 번째 값인 경우 PX4는 유효한 `velocity estimate`를 요구하며 **`TrajectorySetpoint`**메시지를 사용하여 설정점을 지정해야 합니다.

- Topic 리스트

1. [px4_msgs::msg::TrajectorySetpoint](https://github.com/PX4/PX4-Autopilot/blob/main/msg/TrajectorySetpoint.msg)

- 다음 입력 조합이 지원됩니다.
  - 위치 설정값
  - 속도 설정값
  - 가속도 설정값
- 모든 값은 NED(Nord, East, Down) 좌표계로 해석되며 단위는 위치, 속도, 가속도 각각 [m], [m/s], [m/s^2]입니다.

2. px4_msgs::msg::VehicleAttitudeSetpoint

- 다음 입력 조합이 지원됩니다.
  - 다음 입력 조합이 지원됩니다.
    - 쿼터니온 `q_d`+ 추력 설정점 `thrust_body`.
  - 쿼터니온은 드론 본체 FRD 프레임과 NED 프레임 사이의 회전을 나타냅니다.

3. [px4_msgs::msg::VehicleRatesSetpoint](https://github.com/PX4/PX4-Autopilot/blob/main/msg/VehicleRatesSetpoint.msg)
   - 다음 입력 조합이 지원됩니다.
     - `roll`, 및 . `pitch`\_`yawthrust_body`
   - 모든 값은 드론 본체 FRD 프레임에 있습니다. 속도는 [rad/s] 단위이고 Thrust_body는 [-1, 1] 단위로 정규화됩니다.

- [px4_msgs::msg::VehicleThrustSetpoint ](https://github.com/PX4/PX4-Autopilot/blob/main/msg/VehicleThrustSetpoint.msg)+ [px4_msgs::msg::VehicleTorqueSetpoint](https://github.com/PX4/PX4-Autopilot/blob/main/msg/VehicleTorqueSetpoint.msg)
  - 다음 입력 조합이 지원됩니다.
    - `xyz`추력과 `xyz`토크
  - 모든 값은 드론 본체 FRD 프레임에 있으며 [-1, 1]로 정규화됩니다.
  - 리소스를 절약하기 위해 이 모드는 기본적으로 비활성화되어 있습니다. 이를 사용하려면 구독 주제( [dds_topics.yaml](https://github.com/PX4/PX4-Autopilot/blob/main/src/modules/uxrce_dds_client/dds_topics.yaml))목록에 `vehicle_thrust_setpoint`및 `vehicle_torque_setpoint`를 수동으로 추가 하고 펌웨어를 수동으로 다시 컴파일해야 합니다.
  - Thrust는 얼마나 많이 모터를 회전시킬거냐, Torque는 얼마나 많은 힘으로 thrust시킬거냐

# **MAVLink 메시지**

다음 MAVLink 메시지와 특정 필드 및 필드 값은 지정된 프레임에서만 허용됩니다.

# **콥터/VTOL**

- [SET_POSITION_TARGET_LOCAL_NED](https://mavlink.io/en/messages/common.html#SET_POSITION_TARGET_LOCAL_NED)
  - 다음 입력 조합이 지원됩니다.
    - 위치 설정값( `x`, `y`, `z`에만 해당 )
    - 속도 설정값( `vx`, `vy`, `vz`에만 해당 )
    - 가속도 설정값( `afx`, `afy`, `afz`에만 해당 )
    - 위치 설정값 **및** 속도 설정값(속도 설정점은 피드포워드로 사용되며 위치 컨트롤러의 출력에 추가되고 결과는 속도 컨트롤러의 입력으로 사용됩니다.)

      (피드포워드란, 제어 시스템에서 오차가 발생하기 전에 미리 입력을 주는 것)

      (드론 위치 제어에서 속도 설정점을 피드포워드로 사용한다는 말은 위치 오차만 보고 반응하면 늦으니 목표가 움직이는 속도만큼 미리 더해준다는 뜻임.)

    - 위치 설정값 **및** 속도 설정값 **및** 가속도 설정값(속도 및 가속도 설정값은 피드포워드로 사용됩니다. 속도 설정값는 위치 제어기의 출력에 추가되고 결과는 속도 제어기에 대한 입력으로 사용됩니다. 가속도 설정값은 피드포워드에 추가됩니다. 속도 컨트롤러의 출력과 추력 벡터를 계산하는 데 사용).
  - PX4는 다음 `coordinate_frame`값만 지원합니다: [MAV_FRAME_LOCAL_NED ](https://mavlink.io/en/messages/common.html#MAV_FRAME_LOCAL_NED)및 [MAV_FRAME_BODY_NED](https://mavlink.io/en/messages/common.html#MAV_FRAME_BODY_NED)

- [SET_POSITION_TARGET_GLOBAL_INT](https://mavlink.io/en/messages/common.html#SET_POSITION_TARGET_GLOBAL_INT)
  - 다음 입력 조합이 지원됩니다.
    - 위치 설정값( `lat_int`, `lon_int`, `alt`에만 해당 )

      (lat : 위도, lon : 경도, alt : 고도)

    - 속도 설정값( `vx`, `vy`, `vz`에만 해당 )
    - *추력* 설정값( `afx`, `afy`, `afz`에만 해당 )

      **메모**

      가속도 설정값은 정규화된 추력 설정점을 생성하기 위해 매핑됩니다(즉, 가속도 설정값은 "적절하게" 지원되지 않습니다).

    - 위치 설정값 **및** 속도 설정값(속도 설정값은 피드포워드로 사용되며 위치 컨트롤러의 출력에 추가되고 결과는 속도 컨트롤러의 입력으로 사용됩니다.)
  - PX4는 다음 `coordinate_frame`값만 지원합니다: [MAV_FRAME_GLOBAL](https://mavlink.io/en/messages/common.html#MAV_FRAME_GLOBAL).
- [SET_ATTITUDE_TARGET](https://mavlink.io/en/messages/common.html#SET_ATTITUDE_TARGET)
  - 다음 입력 조합이 지원됩니다.
    - `SET_ATTITUDE_TARGET.q`추력 설정값( )을 사용한 자세/방향( `SET_ATTITUDE_TARGET.thrust`).
    - 추력 설정값(`SET_ATTITUDE_TARGET.thrust`)을 사용한 본체 속도( `SET_ATTITUDE_TARGET` `.body_roll_rate`, `.body_pitch_rate`, `.body_yaw_rate`)입니다.

- 오프보드 매개변수

오프보드 모드는 다음 매개변수의 영향을 받습니다.

[이미지: 오프보드 매개변수]
COM_OF_LOSS_T는 오프보드 연결 끊어졌을 때 얼마나 기다릴건지

COM_OBL_RC_ACT는 오프보드 제어 상실하고 전환할 때 어떤 비행 모드 할건지

COM_RC_OVERRIDE 오프보드에서 조종기도 포함(위치모드)할지 안할지

COM_RC_STICK_OV 스틱을 얼마만큼 이동시켰을 때 위치 모드로 전환할거냐

COM_RCL_EXCEPT 조종기가 없어도 되게 하게끔 하는 파라미터

## 10. ROS2 Offboard 제어 기본 예제 C++

c++ 기본 예제

여기서 설정점 전송하고, 오프보드 모드로 전환하고, 아밍하고, 5미터까지 상승시키고 기다림.

이 예제를 할거임.

```cpp
#include<px4_msgs/msg/offboard_control_mode.hpp>
#include<px4_msgs/msg/trajectory_setpoint.hpp>
#include<px4_msgs/msg/vehicle_command.hpp>
#include<px4_msgs/msg/vehicle_control_mode.hpp>
#include<rclcpp/rclcpp.hpp>
#include<stdint.h>

#include<chrono>
#include<iostream>

using namespace std::chrono;
using namespace std::chrono_literals;
using namespace px4_msgs::msg;
```

offboard_control_mode.hpp : topic 헤더임.

trajectory_setpoint : 얘도 trajectory_setpoint 토픽에 대한 해더.

4개 전부 다 사용하는 토픽이다

rclcpp/rclcpp.hpp : ROS2 c++ 개발 핵심 헤더파일.

stdint.h : 스탠다드 인티져

```cpp
classOffboardControl:public rclcpp::Node
{
public:
OffboardControl():Node("offboard_control")
	{

		offboard_control_mode_publisher_=this->create_publisher<OffboardControlMode>("/fmu/in/offboard_control_mode",10);
		trajectory_setpoint_publisher_=this->create_publisher<TrajectorySetpoint>("/fmu/in/trajectory_setpoint",10);
		vehicle_command_publisher_=this->create_publisher<VehicleCommand>("/fmu/in/vehicle_command",10);

		offboard_setpoint_counter_=0;

auto timer_callback= [this]() ->void {

if (offboard_setpoint_counter_==10) {
				// Change to Offboard mode after 10 setpoints
this->publish_vehicle_command(VehicleCommand::VEHICLE_CMD_DO_SET_MODE,1,6);

				// Arm the vehicle
this->arm();
			}

			// offboard_control_mode needs to be paired with trajectory_setpoint
publish_offboard_control_mode();
publish_trajectory_setpoint();

			// stop the counter after reaching 11
if (offboard_setpoint_counter_<11) {
				offboard_setpoint_counter_++;
			}
		};
		timer_=this->create_wall_timer(100ms, timer_callback);
	}
```

- NED vs ENU Frame 차이

NED Frame (PX4가 쓰는 방식) - 항공/드론 분야 표준

N(North) : X축이 북쪽을 가리킴.

E(East) : Y축이 동쪽을 가리킴.

D(Down) : Z축이 지구 중심을 가리킴.

그래서 고도를 높이면 D는 음의 값을 가짐 ! ( - ) 마이너스

ENU Frame (ROS가 쓰는 방식) - 로봇/수학/지리 표준

E(East) : X축이 동쪽을 가리킴

N(North) : Y축이 북쪽을 가리킴

U(Up) : Z축이 위쪽(하늘)을 카리킴.

PX4와 ROS 연동할 때 ROS 패키지인 MAVROS를 사용하여 좌표계를 맞춰줌.

```cpp
void OffboardControl::publish_vehicle_command(uint16_t command,float param1,float param2)
{
	VehicleCommand msg{};
msg.param1= param1;
msg.param2= param2;
msg.command= command;
msg.target_system=1;
msg.target_component=1;
msg.source_system=1;
msg.source_component=1;
msg.from_external=true;
msg.timestamp=this->get_clock()->now().nanoseconds()/1000;
vehicle_command_publisher_->publish(msg);
}

```

- MAVLink Command

드론에게 보내는 행동 지시 코드(숫자)임.

예를 들어 드론에게 이륙해!(22번), 시동 걸어!(400번) 같이 약속된 ID를 보내야 알아들음.

msg.command = command : 무엇을 할지 MAVLink Command ID를 넣음.

msg.param1, 2 : 명령에 필요한 세부 옵션. 예를 들어 이륙해! 했을 때 몇 m 높이까지 올라갈건지 적는 param

msg.target_system = 1 : 명령을 받을 대상. 보통 드론의 id는 1번

msg.from_external = true : 명령이 드론 내부가 아니고, 외부 컴퓨터에서 온거야라는 표시

| **변수 이름 (Enum)** | **숫자 ID** | **의미** | **Param 설명 (대략)** |
|---|---|---|---|
| **`MAV_CMD_COMPONENT_ARM_DISARM`** | **400** | 시동 걸기/끄기 | `param1`: 1(시동), 0(끄기) |
| **`MAV_CMD_NAV_TAKEOFF`** | **22** | 이륙하기 | `param7`: 목표 고도(m) |
| **`MAV_CMD_NAV_LAND`** | **21** | 착륙하기 | (보통 현재 위치에서 착륙) |
| **`MAV_CMD_DO_SET_MODE`** | **176** | 비행 모드 변경 | `param1`: 모드 비트마스크 |

자주 쓰는 MAVLink Command 표시
