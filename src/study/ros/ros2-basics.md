---
title: ROS 2의 노드와 세 가지 통신
summary: ROS 2 Humble 실행 환경 설정부터 노드, 토픽, 서비스, 액션의 차이와 각각을 터미널에서 확인하고 호출하는 명령을 정리했습니다.
kind: 강의 정리
source: 학부연구생
project_id: lab
group:
order: 10
keywords: ROS 2 Humble, 노드, 토픽, 서비스, 액션, DDS
---
ROS 2는 로봇 프로그램을 작은 실행 단위(노드)로 나누고, 노드끼리 정해진 형식의 메시지를 주고받게 하는 미들웨어입니다. 학부연구생 과제에서 PX4 드론을 ROS 2로 제어하기 전에, turtlesim으로 기본 개념을 익히며 정리했습니다.

![talker 노드가 chatter 토픽으로 listener 노드에 메시지를 보내는 그래프](img/ros2-basics-01.png "가장 단순한 ROS 2 통신: 노드 두 개와 토픽 하나")

## 실행 환경

| 설정 | 하는 일 |
|---|---|
| `source /opt/ros/humble/setup.bash` | `apt`로 설치한 ROS 2 패키지가 있는 경로의 명령을 현재 터미널에서 쓸 수 있게 합니다 |
| `~/.bashrc` | 터미널을 열 때마다 먼저 실행되는 설정 파일. 위 `source` 줄을 여기에 넣어 두면 매번 칠 필요가 없습니다 |
| `alias` | 긴 명령에 짧은 이름을 붙입니다. 예를 들어 `humble` 한 단어로 환경을 불러옵니다 |
| `ROS_DOMAIN_ID` | 같은 네트워크의 다른 ROS 2 시스템과 섞이지 않게 그룹 번호를 나눕니다 |

ROS 2의 통신 밑바닥에는 DDS(Data Distribution Service)가 있습니다. OMG가 정한 표준 publish/subscribe 미들웨어로, 실시간성과 확장성을 목표로 합니다. ROS 2가 별도의 마스터 없이 노드끼리 서로를 찾을 수 있는 것도 DDS 덕분입니다.

단위는 길이 m, 질량 kg, 시간 s, 각도는 rad을 씁니다.

## 노드

노드는 실행할 수 있는 가장 작은 단위입니다.

```bash
ros2 run turtlesim turtlesim_node      # ros2 run <패키지> <노드>
ros2 node list
ros2 node info /turtlesim              # 이 노드의 publisher, subscriber, service 목록
```

## 세 가지 통신 방식

| | 토픽 | 서비스 | 액션 |
|---|---|---|---|
| 방향 | 한쪽이 계속 발행, 여러 노드가 구독 | 요청하면 한 번 응답 | 목표를 주면 진행 상황을 받다가 결과를 받음 |
| 어울리는 일 | 센서 값, 속도 명령처럼 계속 흐르는 데이터 | 위치 초기화처럼 한 번 하고 끝나는 일 | 목적지까지 이동처럼 오래 걸리고 중간에 취소할 수 있는 일 |
| 예 | `/turtle1/cmd_vel`, `/turtle1/pose` | `/turtle1/teleport_absolute`, `/reset` | `/turtle1/rotate_absolute` |

### 토픽

토픽 이름과 메시지 형식만 알면 어떤 노드든 구독할 수 있습니다.

```bash
ros2 topic list -t                     # 메시지 형식과 함께
ros2 topic list -v                     # 발행과 구독을 나눠서
ros2 interface show geometry_msgs/msg/Twist
ros2 topic pub --once /turtle1/cmd_vel geometry_msgs/msg/Twist \
  "{linear: {x: 2, y: 0, z: 0}, angular: {x: 0, y: 0, z: 3.6}}"
```

주행 명령인 `cmd_vel`은 `Twist` 형식이고, 3차원 벡터 두 개를 담습니다. `linear`는 x, y, z 방향 속도, `angular`는 각 축을 기준으로 한 회전 속도(roll, pitch, yaw)입니다.

### 서비스

![위쪽 노드의 Service Server와 아래쪽 노드의 Service Client가 request와 response를 주고받는 그림](img/ros2-basics-02.png "서비스: 요청과 응답")

클라이언트가 요청(request)을 보내면 서버가 처리하고 응답(response)을 돌려줍니다. 응답이 비어 있을 수도 있습니다. 함수에 인자 형식이 있듯, 서비스마다 요청과 응답의 형식이 정해져 있습니다.

![TeleportAbsolute 서비스 정의. --- 위에 요청 float32 x, y, theta가 있고 아래 응답은 비어 있다](img/ros2-basics-03.png "서비스 정의: --- 위는 요청, 아래는 응답")

서비스를 처음 쓸 때는 다음 순서로 확인하면 됩니다.

```bash
ros2 service list                                       # 1. 어떤 서비스가 있나
ros2 service type /turtle1/teleport_absolute            # 2. 형식은 turtlesim/srv/TeleportAbsolute
ros2 interface show turtlesim/srv/TeleportAbsolute      # 3. 요청 x, y, theta / 응답 없음
ros2 service call /turtle1/teleport_absolute turtlesim/srv/TeleportAbsolute \
  "{x: 2, y: 2, theta: 1.57}"                           # 4. 호출
ros2 service call /reset std_srvs/srv/Empty {}          # 요청과 응답이 모두 빈 서비스
```

서비스 이름은 namespace로 묶입니다. 거북이 하나는 `turtle1` 아래에 있고, `spawn`으로 하나 더 만들면 `turtle2` 아래에 같은 서비스가 생깁니다.

### 액션

액션은 서비스와 토픽을 합친 구조입니다. 클라이언트가 목표(goal)를 보내면, 서버는 일을 하는 동안 피드백(feedback)을 토픽으로 계속 보내고, 끝나면 결과(result)를 돌려줍니다. "(10, 10)으로 가"라는 목표를 주면 "지금 (1, 1)", "지금 (2, 2)"처럼 진행 상황이 오는 식입니다.

![Action Client와 Server 사이에 send goal, cancel goal, get result는 서비스로, feedback과 status는 토픽으로 오가는 그림](img/ros2-basics-04.png "액션: 목표, 취소, 결과는 서비스, 피드백과 상태는 토픽")

액션 정의에는 `---`가 두 번 있어, 위에서부터 목표, 결과, 피드백의 형식을 차례로 담습니다.

> 계속 흐르는 값은 토픽, 한 번 묻고 답하는 일은 서비스, 오래 걸리며 중간 경과가 필요한 일은 액션입니다.

## 다음 단계

같은 통신을 Python 코드로 다루는 방법은 [rclpy로 토픽과 서비스 다루기](../ros2-python/)에, 이 구조 위에서 PX4 드론에 명령을 보내는 방법은 [PX4 Offboard 제어](../px4-offboard/)에 정리했습니다.
