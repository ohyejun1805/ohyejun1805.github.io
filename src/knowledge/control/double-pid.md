---
title: 이중 루프 PID
kind: 개념
source: 학부연구생
project: 학부연구생 드론, VIO 연구
project_id: lab
group: 
order: 40
summary: 각도 루프 안에 각속도 루프를 둔 이중 PID가 외란에서 더 빨리 회복하는 이유를 정리했습니다.
---
[https://www.youtube.com/watch?v=yMG_2ZDpM8w](https://www.youtube.com/watch?v=yMG_2ZDpM8w)

싱글 PID는 제어가 좀 느슨하게 된다거나, 한쪽이 무거울 때 조종기로 제어해야된다는 등 단점이 존재함. 이를 더블 PID를 배우면서 해결해보자.

더블 PID는 각도의 변화가 아닌 각속도의 변화를 사용

- Limit of basic single PID control in Self-leveling mode

[이미지: Limit of basic single PID control in Self-leveling mode]
싱글 PID의 한계..

[이미지: 싱글 PID 각도 제어]
싱글 PID는 각도 제어임.

[이미지: P 게인 및 D 게인에 따른 진동]
오차를 줄이자고 P 게인을 크게 했더니, 위아래로 진동이 생기고,

오버슈트 줄이자고 D게인을 키우니 잔 진동이 각속도에 따라 생겼었음.

- 그러면 각속도를 제어하면 어떨까?
- Angular rate single PID control

[이미지: Angular rate single PID control]
싱글 PID의 각도를 각속도로, D 제어의 각속도를 각가속도로 변환하면,

목표 각속도에 수렴하게 제어가 작용하므로, 좀 더 부드러운 주행이 가능함.

- System block diagram of angular rate single PID control

[이미지: System block diagram of angular rate single PID control]
아직 싱글 PID 인데, 각도가 아니라 각속도로 하면 어떤 변화가 있는지 알아보자.

이 전에 싱글 PID 오차나 계산값에 다 미분 때리면 각속도겠죠?

각가속도는 매우 민감하게 반응하기 때문에 D 게인값은 작게 잡아야됨.

- Advantage and limit of angular rate PID control

[이미지: Advantage and limit of angular rate PID control]
P 제어에서 각속도를 제어하기 때문에, 목표 각속도보다 드론이 빨리 회전하면, 좀 제동시켜주는 효과도 있음.

D제어로 각가속도 제동을 하기 때문에 조금만 값 주면, 움직임이 되게 부드러워짐.

따라서, 각도 제어에서 각도를 유지하는 특성이랑 각속도 제어에서 부드럽게 움직이는 특성이 같이 필요함.

그러면, 각도에 따라 각속도를 제어하면 어떨까??

- Concept of angular rate control depends on angle error

[이미지: Concept of angular rate control depends on angle error]
이제부터는 단위를 좀 무시하고,

각도 오차 = 목표 각도에서 현재 각도 뺀 값을 “”목표 가속도””로 정의

그만큼 P 제어에 게인 곱해서 더하고 빼주는거지.

[이미지: 수평 상태의 각도 오차와 목표 각속도]
그러면 수평이 되었을 때, 각도 오차가 0이니까, 목표 각속도가 0이 되면서 현재 상태를 유지하려고 함.

그러면 이게 뭐가 장점인데?

[이미지: 목표 각속도에 따른 제동]
목표 각속도가 20이었다가 제어되면 수평 맞추려고 하는데, 목표 각속도가 10도 저 부분에서 10보다 더 빨리 기울어지고 있으면 반대방향으로 제동이 걸림.

쉽게 말하면, 목표보다 차이가 컸을 때는 빨리 제어하고, 목표에 가까워질수록, P 제어에서 제동이 걸리면서 천천히 제어되어간다. 이런 뜻이지.

[이미지: 각도 오차에 따른 각속도 reference 방식]
그 대신 아까 각속도 싱글 PID 제어에 reference 방식이 달라짐.

왜냐면, 아까는 각속도만으로 목표 회전을 계산했는데, 이제는 각도 오차에 따른 각속도 목표니까

목표각도에서 현재각도 뺀 것을 목표 각속도로 하는 방식으로 reference를 수정함.

근데 이렇게 프로그램 적용하고 해보니까, 확실히 부드러워지고 목표 각도로 따라가려고도 하고, 외란에 잘 버티긴 하지만, 목표 각도에 정확히 가지는 않음.

[이미지: 각도 오차와 목표 각속도의 관계]
그 이유에 대해서 생각해보면, 아까 목표 각속도를 목표 각도에서 현재 각도를 뺀 건데, 이게 뭐 30도 정도밖에 안되니까 이게 각속도로 들어가면 1초에 30도 회전밖에 안하는거니까 엄청 느린거임.

그래서 천천히 움직인거고 0도로 수렴도 못했던 거임

그래서 목표각도 - 현재 각도에 얼마를 곱해서 좀 목표 각도에서 멀수록 빨리 접근할 수 있게 만드는거임. 목표 각도에 가까워지면 각속도가 0으로 수렴하게 되는거고.

- System block diagram of cascade feedback control - double loop

[이미지: System block diagram of cascade feedback control - double loop]
목표각도 - 현재 각도에 얼마 곱한 시스템\~ 이거 싱글 PID 각도 제어 하는 거랑 똑같은 거니까

위에처럼 더블 PID 방식이 도입된거임

그냥 각도의 오차를 controller 해서 구하는 loop, 그 각도의 오차를 각속도로 사용해서 각속도 싱글 PID loop하나를 연결한 double loop, 더블 PID 제어임.

[이미지: outer pid loop과 inner pid loop]
각도 제어 하는건 outer pid loop이라 하고, 각속도 제어하는걸 inner pid loop이라고 함.

- 더블 PID 장점

[이미지: 더블 PID 장점]
- 최종 코드

[이미지: 더블 PID 최종 코드]
위에가 outer pid loop 그 pitch_pid값을 inner pid loop 의 목표값에 대입.

- 더블 PID 제어 한계

싱글 input 싱글 output, 제어 대상이 하나인 경우만 pid 제어

회전익 방식은 모터의 속도만 제어하면 되니까 pid 사용할 수 있는거임.

제어 대상이 여러개면 다른 제어가 필요함.

- pid 제어의 종류

[이미지: pid 제어의 종류]
[https://www.youtube.com/watch?v=d17R_sJVhgo](https://www.youtube.com/watch?v=d17R_sJVhgo)

- 롤 및 피지 축 더블 pid 제어
