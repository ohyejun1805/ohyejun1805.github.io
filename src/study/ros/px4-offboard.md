---
title: PX4 Offboard 제어
summary: 기체 밖 컴퓨터에서 ROS 2로 PX4 드론을 움직이는 Offboard 모드의 조건, 설정점 메시지, 좌표계, 모드 전환과 시동을 거는 C++ 예제를 정리했습니다.
kind: 강의 정리
source: 학부연구생
project_id: lab
group:
order: 30
keywords: PX4, Offboard, uORB, TrajectorySetpoint, VehicleCommand, NED
---
> 일부 설명은 [PX4 사용자 가이드](https://docs.px4.io/main/en/flight_modes/offboard.html)(CC BY 4.0)를 옮겨 적고 덧붙였습니다.

비행 컨트롤러(FC) 안에서 도는 제어는 onboard, FC 바깥의 컴퓨터가 FC에 목표를 주는 것은 offboard입니다. 학부연구생 과제에서 이 방식으로 ROS 2 노드가 PX4 드론에 원 궤적, 사각 궤적을 따라 날도록 명령하는 C++ 코드를 작성했습니다.

## PX4와 ROS 2가 이어지는 방식

PX4 내부의 모듈들은 uORB라는 publish/subscribe 메시지 버스로 데이터를 주고받습니다. uXRCE-DDS 브리지가 이 uORB 토픽 일부를 ROS 2 토픽으로 내보내, ROS 2 노드에서 `/fmu/in/...`으로 명령을 넣고 `/fmu/out/...`으로 상태를 읽습니다. 메시지 형식은 `px4_msgs` 패키지에 있습니다.

## 설정점과 Offboard 모드의 조건

드론을 제어한다는 것은 자세, 위치, 속도 같은 목표값, 즉 설정점(setpoint)을 주는 일입니다. 사람의 조종기로는 기울기(자세)만 직접 줄 수 있지만, Offboard 모드에서는 위치, 속도, 가속도, 자세, 각속도, 추력과 토크까지 줄 수 있습니다.

Offboard 모드가 유지되려면 두 가지가 함께 필요합니다.

1. **`OffboardControlMode`를 2 Hz보다 빠르게 계속 보내야 합니다.** 외부 컴퓨터가 살아 있다는 신호이자, 어떤 종류의 설정점을 쓸지 알리는 메시지입니다. 끊기면 PX4가 안전 동작으로 넘어갑니다.
2. **실제 설정점은 `TrajectorySetpoint` 같은 별도 메시지로 보냅니다.** 제자리에 떠 있을 때도 두 메시지가 모두 들어와야 합니다.

```text
# OffboardControlMode
uint64 timestamp     # 시스템 시작 이후 시간 (us)
bool position
bool velocity
bool acceleration
bool attitude
bool body_rate
bool thrust_and_torque
bool direct_actuator
```

필드에는 우선순위가 있습니다. position, velocity, acceleration, attitude, body_rate, thrust_and_torque, direct_actuator 순서로 보고, 처음으로 참인 필드가 제어 방식을 정합니다. 예를 들어 처음 참인 필드가 acceleration이면 PX4는 유효한 속도 추정값을 요구하고, 설정점은 `TrajectorySetpoint`로 받아야 합니다.

## 설정점 메시지

| 메시지 | 담는 값 | 좌표계와 단위 |
|---|---|---|
| `TrajectorySetpoint` | 위치, 속도, 가속도 | NED, m, m/s, m/s² |
| `VehicleAttitudeSetpoint` | 자세 쿼터니언 `q_d`와 추력 `thrust_body` | 쿼터니언은 기체 FRD와 NED 사이 회전 |
| `VehicleRatesSetpoint` | roll, pitch, yaw 각속도와 추력 | 기체 FRD, rad/s, 추력은 -1~1 |
| `VehicleThrustSetpoint` + `VehicleTorqueSetpoint` | xyz 추력과 xyz 토크 | 기체 FRD, -1~1로 정규화 |

추력과 토크 방식은 자원을 아끼려고 기본으로 꺼져 있습니다. 쓰려면 `dds_topics.yaml`의 구독 목록에 두 토픽을 추가하고 펌웨어를 다시 빌드해야 합니다.

### 피드포워드

MAVLink의 `SET_POSITION_TARGET_LOCAL_NED`처럼 위치와 속도를 함께 주면, 속도는 피드포워드로 쓰입니다. 위치 제어기의 출력에 속도 설정점을 더해 속도 제어기의 입력으로 넣는 방식입니다. 위치 오차가 생긴 뒤에야 반응하면 늦으니, 목표가 움직이는 속도만큼 미리 더해 주는 것입니다. 가속도까지 주면 가속도는 추력 벡터 계산에 피드포워드로 더해집니다.

## 좌표계: NED와 ENU

| | NED (PX4) | ENU (ROS) |
|---|---|---|
| x | 북 | 동 |
| y | 동 | 북 |
| z | 아래 | 위 |
| 쓰는 분야 | 항공, 드론 | 로봇, 지리 |

NED에서는 z축이 땅을 향하므로, 5 m 위로 올라가려면 z에 -5를 넣어야 합니다. MAVROS를 거치면 변환해 주지만, `px4_msgs`로 직접 통신할 때는 ROS 쪽 ENU 값을 NED로 바꿔서 보내야 합니다.

## Offboard 관련 파라미터

| 파라미터 | 정하는 것 |
|---|---|
| `COM_OF_LOSS_T` | Offboard 연결이 끊긴 뒤 안전 동작까지 기다리는 시간(초) |
| `COM_OBL_RC_ACT` | Offboard 제어를 잃었을 때 넘어갈 비행 모드(위치, 고도, 수동, 복귀, 착륙) |
| `COM_RC_OVERRIDE` | 스틱을 움직이면 위치 모드로 넘어갈지 여부. Offboard에서는 기본 꺼짐 |
| `COM_RC_STICK_OV` | 위치 모드로 넘어가는 스틱 이동량 |
| `COM_RCL_EXCEPT` | 조종기 신호가 없어도 안전 동작을 하지 않을 모드 |

## C++ 기본 예제: 모드 전환, 시동, 상승

설정점을 먼저 보내고, Offboard 모드로 바꾸고, 시동을 건 뒤 5 m까지 올라가 기다리는 예제입니다.

```cpp
class OffboardControl : public rclcpp::Node {
public:
  OffboardControl() : Node("offboard_control") {
    offboard_control_mode_publisher_ =
        create_publisher<OffboardControlMode>("/fmu/in/offboard_control_mode", 10);
    trajectory_setpoint_publisher_ =
        create_publisher<TrajectorySetpoint>("/fmu/in/trajectory_setpoint", 10);
    vehicle_command_publisher_ =
        create_publisher<VehicleCommand>("/fmu/in/vehicle_command", 10);
    offboard_setpoint_counter_ = 0;

    auto timer_callback = [this]() -> void {
      if (offboard_setpoint_counter_ == 10) {
        publish_vehicle_command(VehicleCommand::VEHICLE_CMD_DO_SET_MODE, 1, 6);  // Offboard로
        arm();                                                                 // 시동
      }
      publish_offboard_control_mode();     // 두 메시지는 항상 짝으로
      publish_trajectory_setpoint();
      if (offboard_setpoint_counter_ < 11) offboard_setpoint_counter_++;
    };
    timer_ = create_wall_timer(100ms, timer_callback);   // 10 Hz
  }
};
```

- 타이머가 100 ms마다, 즉 10 Hz로 돌아 2 Hz 조건을 넉넉히 넘깁니다.
- PX4는 설정점이 이미 들어오고 있어야 Offboard 모드 전환을 받아 줍니다. 그래서 설정점을 10번 먼저 보낸 뒤 모드를 바꿉니다.
- `DO_SET_MODE`의 param1 = 1은 사용자 정의 모드를 쓴다는 뜻이고, param2 = 6이 PX4의 Offboard 모드입니다.

### `VehicleCommand`로 명령 보내기

```cpp
void OffboardControl::publish_vehicle_command(uint16_t command, float param1, float param2) {
  VehicleCommand msg{};
  msg.command = command;           // 무엇을 할지 (MAVLink 명령 번호)
  msg.param1 = param1;             // 명령별 세부 값
  msg.param2 = param2;
  msg.target_system = 1;           // 받을 기체 ID
  msg.target_component = 1;
  msg.source_system = 1;
  msg.source_component = 1;
  msg.from_external = true;        // 기체 밖에서 온 명령
  msg.timestamp = get_clock()->now().nanoseconds() / 1000;   // us
  vehicle_command_publisher_->publish(msg);
}
```

자주 쓰는 MAVLink 명령은 다음과 같습니다.

| 명령 | 번호 | 의미 | 주요 파라미터 |
|---|---|---|---|
| `MAV_CMD_COMPONENT_ARM_DISARM` | 400 | 시동 걸기, 끄기 | param1: 1 시동, 0 끄기 |
| `MAV_CMD_NAV_TAKEOFF` | 22 | 이륙 | param7: 목표 고도(m) |
| `MAV_CMD_NAV_LAND` | 21 | 착륙 | 보통 현재 위치에 착륙 |
| `MAV_CMD_DO_SET_MODE` | 176 | 비행 모드 변경 | param1: 모드 플래그, param2: 주 모드 |

> Offboard 제어의 핵심은 두 가지입니다. 살아 있다는 신호(`OffboardControlMode`)를 끊지 않는 것, 그리고 z축 부호처럼 좌표계를 PX4 기준으로 맞추는 것입니다.

이 구조 위에서 경로 계획 결과를 보낸 사례는 [RRT*를 PX4 드론에 적용하기](../../planning/rrt-star-px4/)에 있습니다.
