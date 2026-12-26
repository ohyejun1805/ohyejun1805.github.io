---
title: RRT*: PX4 드론 경로 계획 적용
kind: 적용 기록
source: 학부연구생
project: 학부연구생 드론, VIO 연구
project_id: lab
group: 
order: 40
summary: RRT*로 만든 경로를 ROS 2 노드에서 PX4 TrajectorySetpoint로 보내 드론을 비행시킨 코드입니다.
---
```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.clock import Clock
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy

import math
import random
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import time

from visualization_msgs.msg import Marker, MarkerArray
from geometry_msgs.msg import Point
from std_msgs.msg import ColorRGBA
from px4_msgs.msg import TrajectorySetpoint, VehicleCommand, OffboardControlMode, VehicleOdometry

# ==========================================
# [설정] 드론 물리 모델 및 환경 설정
# ==========================================
DRONE_RADIUS = 0.5        # X500 드론 크기 (m) + 여유분
HOVER_POWER_W = 200.0     # 호버링 평균 소비 전력 (Watt)
AVG_SPEED_MPS = 5.0       # 평균 비행 속도 (m/s)
JOULES_PER_METER = HOVER_POWER_W / AVG_SPEED_MPS # 1m 이동당 에너지 (J)

OBSTACLE_LIST = [
    (5.0, 5.0, 1.0),   # (x, y, radius)
    (3.0, 6.0, 2.0),
    (3.0, 8.0, 2.0),
    (7.0, 5.0, 2.0),
    (9.0, 5.0, 2.0),
    (6.0, 12.0, 1.5),
    (4.0, 10.0, 1.0)
]

START_POS = [0.0, 0.0]
GOAL_POS = [8.0, 13.0]
MAP_BOUNDS = [-2, 15]  # 맵 크기 (min, max)

# ==========================================
# [Class] RRT* 알고리즘 (파일 분리 없이 통합)
# ==========================================
class RRTStarPlanner:
    class Node:
        def __init__(self, x, y):
            self.x = x
            self.y = y
            self.cost = 0.0
            self.parent = None

    def __init__(self, start, goal, obstacle_list, rand_area, 
                 expand_dis=2.0, path_resolution=0.5, goal_sample_rate=10, max_iter=500,
                 connect_circle_dist=50.0, robot_radius=0.5):
        self.start = self.Node(start[0], start[1])
        self.goal = self.Node(goal[0], goal[1])
        self.min_rand = rand_area[0]
        self.max_rand = rand_area[1]
        self.expand_dis = expand_dis
        self.path_resolution = path_resolution
        self.goal_sample_rate = goal_sample_rate
        self.max_iter = max_iter
        self.obstacle_list = obstacle_list
        self.connect_circle_dist = connect_circle_dist
        self.robot_radius = robot_radius
        self.node_list = []

    def plan_one_step(self, i):
        """한 스텝씩 실행 (애니메이션/ROS publish용)"""
        # 1. Random Sampling
        if random.randint(0, 100) > self.goal_sample_rate:
            rnd = self.Node(
                random.uniform(self.min_rand, self.max_rand),
                random.uniform(self.min_rand, self.max_rand))
        else:
            rnd = self.Node(self.goal.x, self.goal.y)

        # 2. Nearest Node
        nearest_ind = self.get_nearest_node_index(self.node_list, rnd)
        nearest_node = self.node_list[nearest_ind]

        # 3. Steer
        new_node = self.steer(nearest_node, rnd, self.expand_dis)
        
        # 4. Cost Calculation
        new_node.cost = nearest_node.cost + math.hypot(new_node.x - nearest_node.x, new_node.y - nearest_node.y)

        # 5. Collision Check & RRT* Logic
        if self.check_collision(new_node, self.obstacle_list, self.robot_radius):
            near_inds = self.find_near_nodes(new_node)
            
            # (RRT*) Choose Parent
            node_with_updated_parent = self.choose_parent(new_node, near_inds)
            
            if node_with_updated_parent:
                # (RRT*) Rewire
                self.rewire(node_with_updated_parent, near_inds)
                self.node_list.append(node_with_updated_parent)
                return node_with_updated_parent # Added node
            else:
                self.node_list.append(new_node)
                return new_node
        return None

    def steer(self, from_node, to_node, extend_length=float("inf")):
        new_node = self.Node(from_node.x, from_node.y)
        d, theta = self.calc_distance_and_angle(new_node, to_node)

        if extend_length > d:
            extend_length = d

        new_node.x += extend_length * math.cos(theta)
        new_node.y += extend_length * math.sin(theta)
        new_node.parent = from_node
        return new_node

    def choose_parent(self, new_node, near_inds):
        if not near_inds: return None
        costs = []
        for i in near_inds:
// … (원문 코드 404줄 중 생략)
```

[이미지: image.png]
[이미지: image.png]
