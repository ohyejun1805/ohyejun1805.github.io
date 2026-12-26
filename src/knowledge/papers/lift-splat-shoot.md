---
title: Lift, Splat, Shoot: 논문 리뷰
kind: 논문
source: 학부연구생
project: 
project_id: 
group: 
order: 20
summary: 여러 카메라 영상을 깊이 분포로 3차원에 올려 BEV 표현을 만드는 Lift, Splat, Shoot 논문 리뷰입니다.
---
Jonah Philion, Sanja Fidler

- Abstract

배경 : 자율주행 하려면 여러 대의 카메라 view data들을 통합해서, motion planning에 필수적인 BEV(Bird’s eye view) 표현을 생성해야 함. 기존 방식은 카메라들을 독립적으로 처리해서 융합하였는데, 이 모델은 그걸 end to end로 수행하겠다.

Lift : 각 카메라의 2차원 이미지를 3차원 공간으로 변환

Splat : 변환해서 생성된 여러 카메라의 원뿔형 점구름을 차량 중심의 BEV grid에 투영, pooling

Shoot : 생성된 BEV cost map에 수많은 후보 궤적(template trajectories)들을 투영, 가장 낮은 궤적을 선택하여 motion planning 수행

핵심 성과 : 특정 카메라에 의존하지 않고, 캘리브레이션의 robust를 높임

- Introduction

전통 컴퓨터 비전과 자율주행 환경에서의 인식의 근본적인 차이가 있다

1. 전통적인 비전의 한계 : frame 별로 해석하는 전통적인 컴퓨터 비전은 동일한 좌표계에서의 출력을 얘기함. 즉, 좌표계가 중요한 자율주행 환경과 차이가 있다.
2. 자율주행 환경의 특수성 : 자율주행의 목적이 여러 대 카메라를 BEV를 가지고, 내 차(ego-frame)의 정보를 얻어내야 한다는 것
3. 패러다임 불일치 : 각 카메라별로 인식 결과를 내고, 하나로 통합하면 여러 센서의 정보를 유기적으로 융합하거나 end to end learning를 수행하는데 제약이 있다.

- conclusion

효율적인 BEV 표현 학습 : 카메라의 수나 구성에 상관없이 임의의 카메라 rigs들로부터 직접 조감도 표현을 생성하는 아키텍처를 설계함. 실제 depth 정보 없이 학습이 가능함.

지금은 단일 시점, one frame에서만 작동하지만, multiple time steps를 함께 활용해야 할 필요성이 있다.

| 몰랐던 단어 | 뜻 |
| --- | --- |
| frustum | 원뿔대 |
| rasterize | 2차원화하다 |
| baked into | 당연한 요소로 생각하는 고정관념 느낌 |
