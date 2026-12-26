---
title: Hungarian Algorithm
kind: 알고리즘
source: 자율주행 동아리
project: 자율주행 동아리 LiDAR 인지
project_id: gigacha
group: 
order: 30
summary: track과 detection 사이 거리로 cost matrix를 만들고, 합이 가장 작은 짝을 찾는 매칭 알고리즘입니다.
---
매칭 알고리즘이라고 보면 됨.

여기서 이제 Cost Matrix라는 것도 나오는데

이제 track과 detection과 짝을 지어주는건데

두 track과 detection 간의 거리가 다 찍히는데, 이게 높을 수록 cost가 크다고 정의하는 알고리즘임.

즉, cost sum = 모든 cost 비용을 합했을 때 제일 작은 값을 가지는 최적의 solution을 찾아주는것이

헝가리안 알고리즘의 핵심인 것임.

적용 방법은

1. cost matrix를 만들어야됨. 누구랑 누가 얼마나 먼지를 일단 다 정리
2. 헝가리안 알고리즘에 cost matrix를 전해주면,
3. 알고리즘이 cost sum이 제일 최소가 되는 리스트를 줌.
4. 그 리스트를 update 하는것이지.

Munkres 알고리즘

먼저 각 행(track)별로 가장 낮은 cost인 사람들 다 뺌.

그 다음에 열(detection)중에 어떤 track도 0이 아닌 detection 중 가장 작은 값을 열에 빼줍니다.

0인 값들을 다 집어가서 최적해를 구하는 구하는 방식이다.

근데 이게 둘 다 0일 때는 뭘 선택해야될지 잘 모름.

헝가리안 알고리즘 개선 방향이 이거야. 다음에 더 최적화 하자.
