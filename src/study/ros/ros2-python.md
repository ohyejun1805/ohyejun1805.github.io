---
title: rclpy로 토픽과 서비스 다루기
summary: Python의 rclpy로 노드를 만들어 토픽을 구독하고 발행하는 방법, 서비스 클라이언트를 호출하는 방법, ROS 코드에 자주 나오는 Python 클래스 문법을 정리했습니다.
kind: 강의 정리
source: 학부연구생
project_id: lab
group:
order: 20
keywords: rclpy, publisher, subscriber, service client, callback, Python 클래스
---
[ROS 2의 노드와 세 가지 통신](../ros2-basics/)에서 터미널 명령으로 해 본 일을 Python 코드로 옮깁니다. rclpy(ROS Client Library for Python)는 노드 생성, 통신 등 Python에서 ROS 2를 쓰는 데 필요한 기능을 모두 담은 기본 라이브러리입니다. 실습은 Jupyter Notebook에서 turtlesim을 띄워 놓고 했습니다.

## 토픽 구독하기

거북이의 현재 위치를 알려 주는 `/turtle1/pose`를 구독합니다. 구독하려면 토픽 이름과 메시지 형식(`turtlesim/msg/Pose`)을 알아야 합니다.

```python
import rclpy as rp
from turtlesim.msg import Pose

rp.init()                                   # rclpy 초기화
test_node = rp.create_node('sub_test')      # 'sub_test'라는 이름의 노드

def callback(data):                         # 메시지가 올 때마다 실행
    print("X :", data.x, "Y :", data.y, "Theta :", data.theta)

test_node.create_subscription(Pose, '/turtle1/pose', callback, 10)
rp.spin_once(test_node)                     # 한 번만 처리
# rp.spin(test_node)                        # 계속 처리
```

| 코드 | 의미 |
|---|---|
| `create_subscription(형식, 토픽, 콜백, 10)` | 이 형식의 메시지만 이 토픽에서 받고, 오면 콜백을 실행. 큐에는 최신 10개까지 보관 |
| `spin_once` | 들어온 메시지를 한 번 처리하고 돌아옴 |
| `spin` | 노드가 끝날 때까지 계속 처리 |

구독에는 반드시 콜백 함수가 있어야 합니다.

### 받는 횟수 제한하기

`spin`은 멈추지 않으므로, 카운터를 두고 일정 횟수가 넘으면 예외를 던져 빠져나옵니다.

```python
cnt = 0

def callback(data):
    global cnt          # 함수 안에서 전역 변수를 고치려면 global이 필요
    cnt += 1
    print(cnt, data)
    if cnt > 3:
        raise Exception("Subscription Stop!")
```

C++에서는 전역 변수를 함수 안에서 바로 고칠 수 있지만, Python은 함수 안에서 전역 변수를 읽을 수만 있고 값을 바꾸려면 `global`로 선언해야 합니다.

## 토픽 발행하기

거북이에게 속도 명령(`Twist`)을 보냅니다.

```python
import rclpy as rp
from geometry_msgs.msg import Twist

rp.init()
test_node = rp.create_node('pub_test')

msg = Twist()             # 모든 값이 0인 빈 메시지
msg.linear.x = 2.0        # 앞으로 2 m/s
msg.angular.z = 2.0       # z축 기준 2 rad/s 회전

pub = test_node.create_publisher(Twist, '/turtle1/cmd_vel', 10)

cnt = 0
def timer_callback():
    global cnt
    cnt += 1
    pub.publish(msg)
    if cnt > 3:
        raise Exception("Publish Stop!")

timer = test_node.create_timer(1, timer_callback)   # 1초마다 실행
rp.spin(test_node)
```

`create_publisher`로 "이 형식의 메시지를 이 토픽으로 보내겠다"고 선언하고, 타이머 콜백에서 1초마다 발행합니다. 거북이는 원을 그리며 움직이다 네 번 만에 멈춥니다.

## 서비스 클라이언트

`/turtle1/teleport_absolute` 서비스로 거북이를 순간 이동시킵니다. 이 서비스는 요청에 x, y, theta가 있고 응답은 없습니다.

```python
import rclpy as rp
from turtlesim.srv import TeleportAbsolute

rp.init()
test_node = rp.create_node('client_test')
cli = test_node.create_client(TeleportAbsolute, '/turtle1/teleport_absolute')

req = TeleportAbsolute.Request()   # x=0.0, y=0.0, theta=0.0
req.x = 3.

cli.call_async(req)                # 요청을 비동기로 보냄
rp.spin_once(test_node)            # 실제로 처리되도록 한 번 돌림
```

`create_client`의 정확한 인자는 rclpy 공식 문서의 `Node` 클래스에서 확인했습니다. `call_async`는 응답을 기다리지 않고 바로 돌아오므로, `spin_once`로 노드를 돌려야 요청이 처리됩니다.

## ROS 코드에 자주 나오는 Python 클래스

ROS 2 노드는 보통 `Node`를 상속한 클래스로 작성합니다. 사인 함수를 그리는 클래스로 문법을 연습했습니다.

```python
import numpy as np

class DrawSin:
    def __init__(self, amp, freq, bias, end_time):
        self.amp, self.freq, self.bias, self.end_time = amp, freq, bias, end_time

    def calc_sin(self):
        self.t = np.arange(0, self.end_time, 0.01)      # 0부터 end_time 전까지 0.01 간격
        return self.amp * np.sin(2 * np.pi * self.freq * self.t) + self.bias

class DrawSinusoidal(DrawSin):                         # 상속: DrawSin의 기능을 그대로 씀
    def __init__(self, amp, freq, bias, end_time, ts):
        super().__init__(amp, freq, bias, end_time)     # 부모의 초기화를 먼저 실행
        self.ts = ts                                    # 새 변수 추가

    def calc_sin(self):                                 # 오버라이딩: 같은 이름으로 덮어쓰기
        self.t = np.arange(0, self.end_time, self.ts)
        return self.amp * np.sin(2 * np.pi * self.freq * self.t) + self.bias
```

| 문법 | 의미 |
|---|---|
| `__init__`, `self` | 객체를 만들 때 실행되는 초기화. `self`는 만들어진 객체 자신 |
| `obj.__dict__` | 객체에 어떤 변수가 어떤 값으로 들어 있는지 확인 |
| 상속 `class B(A)` | A의 변수와 메서드를 B에서 그대로 사용 |
| 오버라이딩 | 부모의 메서드를 같은 이름으로 다시 정의해 덮어씀 |
| `super().__init__()` | 자식에서 `__init__`을 새로 쓰면 부모의 초기화가 사라지므로, 부모 것을 먼저 불러 변수를 살림 |

`super()` 없이 `__init__`에 `self.ts`만 넣으면 `__dict__`에 `ts`만 남고 나머지 변수가 사라집니다. 샘플 간격 `ts`를 0.01로 두면 곡선이 매끄럽고, 0.1로 키우면 각지게 끊겨 보입니다.
