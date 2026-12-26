---
title: 카메라, LiDAR 보정 조사
kind: 조사, 사용법
source: 학부연구생
project: 학부연구생 험지 인지 연구
project_id: lab
group: 
order: 30
summary: 센서 고정, MATLAB 보정 앱, 분할 결과를 점군 비용지도로 옮기는 방법까지 카메라와 LiDAR 보정 절차를 조사했습니다.
---
1. 하드웨어 고정

lidar랑 camera를 calibration 한 후에도 위치(카메라와 라이더)간의 위치가 절대 변하면 안되기 때문에 3D printing 같은 걸로 마운트를 설계하는 과정이 반드시 필요함.

주행 중에 험지 진동으로 센서가 1mm 혹은 1도만 틀어져도 오차가 엄청나지기 때문에 캘리브레이션 완료 후에도 두 센서의 상대적인 위치나 각도가 절대 변하면 안됨.

2. MATLAB calibration

MATLAB에서 camera와 lidar의 calibration app 이 존재한다고 함(제미나이에서 추천한 방식)

큰 과정은 체커보드를 들고, 카메라와 라이다의 동시 각도에서 막 움직이면서 rosbag 을 땀.

카메라 rgb랑 lidar point cloud 쌍을 추출해서 넣어주면, 체커보드 모서리 픽셀이랑 라이다 포인트에서의 체커보드의 평면 3D 좌표를 매칭에서 카메라와 라이더 간의 틀어진 각도와 거리를 계산해줌.

3. 코스트맵 mapping

이렇게 두 센서 간 상대위치 오차를 구하면, 라이다의 3D point 좌표를 행렬에 넣으면 카메라 이미지 픽셀 값이 나옴. 그러면 이제 segformer로 이미지 넣어서 segmentation으로 cost 구하면, 그 픽셀 cost 정보를 3D 포인트에 입히는거임.

추천 github 자료:
