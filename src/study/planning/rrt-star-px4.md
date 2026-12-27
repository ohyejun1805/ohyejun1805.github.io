---
title: RRT*를 PX4 드론에 적용하기
summary: RRT*로 찾은 경로를 ROS 2 노드에서 RViz로 보여 주고 PX4의 TrajectorySetpoint로 보내 드론을 비행시킨 코드와, 반복할수록 경로 에너지가 줄어든 결과를 정리했습니다.
kind: 적용 기록
source: 학부연구생
project_id: lab
group:
order: 20
keywords: RRT*, PX4, ROS 2, Offboard, TrajectorySetpoint, RViz
---
[RRT와 RRT*의 원리](../rrt-and-rrt-star/)를 공부한 뒤, PythonRobotics의 RRT* 코드를 ROS 2 노드 하나로 옮겼습니다. 노드가 원형 장애물 사이에서 경로를 찾고, 트리가 자라는 모습을 RViz에 띄우고, 완성된 경로를 PX4 드론(X500)에 보냅니다.

## 환경과 드론 설정

```python
DRONE_RADIUS = 0.5        # X500 드론 크기 + 여유분 (m)
HOVER_POWER_W = 200.0     # 호버링 평균 소비 전력 (W)
AVG_SPEED_MPS = 5.0       # 평균 비행 속도 (m/s)
JOULES_PER_METER = HOVER_POWER_W / AVG_SPEED_MPS   # 1 m 이동당 에너지 (J)

OBSTACLE_LIST = [(5.0, 5.0, 1.0), (3.0, 6.0, 2.0), (3.0, 8.0, 2.0),
                 (7.0, 5.0, 2.0), (9.0, 5.0, 2.0), (6.0, 12.0, 1.5), (4.0, 10.0, 1.0)]  # (x, y, 반지름)
START_POS, GOAL_POS = [0.0, 0.0], [8.0, 13.0]
MAP_BOUNDS = [-2, 15]
```

- 장애물은 (x, y, 반지름)으로 둔 원기둥 7개입니다.
- 충돌 검사에 드론 반지름 0.5 m를 더해, 드론을 점이 아닌 원으로 다룹니다.
- 경로의 비용을 에너지로도 보기 위해, 200 W로 5 m/s를 날 때 1 m당 40 J이 든다고 단순화했습니다. 경로 길이에 이 값을 곱하면 예상 에너지가 됩니다.

## 한 번에 한 스텝씩 도는 RRT*

ROS 노드에서는 트리가 자라는 과정을 실시간으로 보여 주려고, 반복 한 번을 `plan_one_step`으로 떼어 냈습니다.

```python
def plan_one_step(self, i):
    # 1. 샘플: 10% 확률로 목표점, 아니면 맵 안의 무작위 점
    if random.randint(0, 100) > self.goal_sample_rate:
        rnd = self.Node(random.uniform(self.min_rand, self.max_rand),
                        random.uniform(self.min_rand, self.max_rand))
    else:
        rnd = self.Node(self.goal.x, self.goal.y)

    nearest_node = self.node_list[self.get_nearest_node_index(self.node_list, rnd)]   # 2. 가장 가까운 노드
    new_node = self.steer(nearest_node, rnd, self.expand_dis)                         # 3. 최대 2 m 뻗기
    new_node.cost = nearest_node.cost + math.hypot(new_node.x - nearest_node.x,
                                                   new_node.y - nearest_node.y)        # 4. 비용

    if self.check_collision(new_node, self.obstacle_list, self.robot_radius):         # 5. 충돌 없으면
        near_inds = self.find_near_nodes(new_node)
        node = self.choose_parent(new_node, near_inds)      # RRT*: 더 싼 부모 고르기
        if node:
            self.rewire(node, near_inds)                     # RRT*: 이웃의 부모 바꾸기
            self.node_list.append(node)
            return node
        self.node_list.append(new_node)
        return new_node
    return None
```

| 단계 | 하는 일 | 주요 파라미터 |
|---|---|---|
| 샘플 | 목표 쪽으로 가끔 치우쳐 뽑기(goal bias) | `goal_sample_rate=10` |
| 뻗기 | 가장 가까운 노드에서 샘플 쪽으로 이동 | `expand_dis=2.0`, `path_resolution=0.5` |
| 충돌 검사 | 드론 반지름을 더한 원과 장애물 원이 겹치는지 | `robot_radius=0.5` |
| 부모 고르기 | 반경 안의 이웃 중 비용이 가장 작은 쪽에 연결 | `connect_circle_dist=50.0` |
| rewire | 새 노드를 거치는 편이 싸면 이웃의 부모를 바꿈 | |

`steer`는 두 노드 사이의 거리와 각도를 구해, 거리가 `expand_dis`보다 멀면 그만큼만 나아갑니다. 반복은 최대 500번입니다.

## ROS 2 노드의 역할

| 구분 | 내용 |
|---|---|
| 시각화 발행 | `/visual/rrt_tree`(트리), `/visual/obstacles`(장애물), `/visual/best_path`(현재 최적 경로)를 `MarkerArray`로 RViz에 표시 |
| PX4 연결 | `px4_msgs`의 `OffboardControlMode`, `VehicleCommand`, `TrajectorySetpoint`를 발행하고 `VehicleOdometry`를 구독 |
| 비행 | 완성된 경로점을 차례로 `TrajectorySetpoint`에 넣어 Offboard 모드로 비행 |

PX4와 주고받는 QoS 설정, Offboard 모드 진입 순서는 [PX4 Offboard 제어](../../ros/px4-offboard/)에 정리했습니다.

![RViz에 원기둥 장애물, 파란 RRT* 트리, 초록 최적 경로가 표시되고 옆 터미널에 PX4 통신 로그가 보이는 화면](img/rrt-star-px4-01.png "RViz에서 본 RRT* 트리와 최적 경로")

## 결과: 반복할수록 줄어드는 경로 에너지

![반복 횟수에 따라 예상 에너지가 약 1,127 J에서 약 798 J까지 계단식으로 줄어드는 그래프](img/rrt-star-px4-02.png "RRT* 반복에 따른 예상 에너지. 29.2% 감소")

첫 경로를 찾은 뒤에도 반복을 이어 가면, rewire가 더 짧은 우회로를 찾을 때마다 비용이 계단처럼 떨어집니다. 이 실행에서는 약 1,127 J에서 약 798 J로 29.2% 줄었습니다. 1 m당 40 J로 환산했으므로 경로 길이로는 약 28 m에서 약 20 m로 줄어든 셈입니다.

> RRT는 처음 찾은 경로에서 멈추지만, RRT*는 시간을 더 줄수록 경로가 짧아집니다. 그래프의 계단 하나하나가 rewire가 지름길을 찾은 순간입니다.

에너지 모델은 호버링 전력과 평균 속도로 만든 단순 환산이라, 실제 비행 에너지와는 다를 수 있습니다. 가속, 고도 변화, 바람은 반영하지 않았습니다.
