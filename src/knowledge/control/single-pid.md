---
title: 단일 루프 PID
kind: 개념
source: 학부연구생
project: 학부연구생 드론, VIO 연구
project_id: lab
group: 
order: 30
summary: 드론 자세 제어 영상을 보며 단일 루프 PID에서 P, I, D 항이 응답에 주는 영향을 정리했습니다.
---
[https://www.youtube.com/watch?v=6MVxqcs4Kg0&t=555s](https://www.youtube.com/watch?v=6MVxqcs4Kg0&t=555s)

- DJI phantom2 roll-axis control demonstration

DJI 팬텀2의 자세 제어 성능

[이미지: DJI phantom2 roll-axis control demonstration]
손으로 툭툭 치거나 잡아당기는 외압이 들어왔을 때 팬텀 2는 회복하는데 시간이 좀 걸림.

그리고 바로 0도로 돌아가는게 아니고 반대로 꺾는 오버슈트가 발생하고 다시 0도로 돌아옴.

어떠한 상황에도 오버슈트를 한번만 작용함.

우리 드론도 이런 제어를 목표로 함.

\<References for Drone PID Control - MATLAB Channel>

MATLAB 유튜브 채널에 Drone simulation and control, Understanding PID Control 두 개 참고하면 좋음. 그림으로 잘 설명되어 있다네

Joop Brokking에 Project YMFC-3D part 5- quadcopter PID controller and PID tuning 이것도 보면 좋음. 근데 코드 다르긴함. 고도 제어 gps 제어도 다루고 있음.

[이미지: 드론 모터의 회전방향과 비행방향]
모토의 회전방향과 속도를 증가감소시키면서 비행방향을 결정

[이미지: 모터 회전 속도에 따른 Roll, Pitch, Yaw 방향]
모터의 회전 속도에 따라서 Roll, Pitch, Yaw 방향을 결정할 수 있음.

회전속도는 둘 씩 쌍으로 증가하거나 감소해야 되고,

M1,M3가 시계방향, M2, M4가 반시계 방향으로 회전함.

내 모터속도를 4개 똑같이 증가시키면 위로 상승함

- Open - loop control vs Closed - loop (Feedback) Control

[이미지: Open - loop control vs Closed - loop (Feedback) Control]
Open loop control은 피드백 반영이 없음. 조종기로 조종하는 느낌

현재 상태를 측정하는 sensor가 있고, 이 측정값을 토대로 feedback이 형성됨.

PID 제어도 closed-loop control

- feedback control 왜 필요해?

[이미지: 드론 feedback control]
feedback이 없으면 위에 드론 사진 같은 회전익 형태는 호버링이나 안정적인 비행이 불가능함.

사람의 control 로는 제어가 불가능해 PID 제어를 통해 feedback control 해야됨.

목표값과 현재값의 차이를 줄여가며 목표치에 수렴하도록 제어하는 방식이고,

제어를 하면서 변경된 현재값을 다시 제어해 반영

제어에 의해 현재 상태가 변해야 됨. 현재 상태를 측정하는 센서가 필요함.

feed forward control - 궁금하면 구글에 찾아봐

feedback control이랑 같이 사용되는 거임.

- System block diagram of basic feedback control

[이미지: System block diagram of basic feedback control]
Reference, r(t) : 목표값임. 우리가 원하는 상태

Measured value : sensor로 측정된 현재 상태값

Error, e(t) : 목표값에서 측정값을 뺀 오차 값

Control signal, u(t) : error 오차값을 controller에 입력으로 넣어주면 나오는 제어값

Plant/ Process : 이 제어값이 적용되는 것, 드론에서는 모터 같은 거

y(t)는 현재 상태의 변화

이걸 센서로 또 감지되고 오차 구하고 컨트롤하고 의 반복

[이미지: 드론에 적용한 feedback control 블록선도]
이걸 우리가 하는 드론에 적용하면 위와 같음.

오차로 제어값을 도출해내는 controller를 우리는 PID controller를 사용할 것임.

- System block diagram of classic PID control - single

[이미지: System block diagram of classic PID control - single]
PID 제어 방식은 오래됐는데 구조가 간단하고 성능이 뛰어나서. 제어가 필요한 모든 시스템에 다 사용 가능.

PID 제어는 총 3개의 제어값을 합한 값으로 제어 시그널을 받아내는 방식이고,

P(Proportional) : 오차에 비례하는 제어값, 오차의 크기에 비례하여 제어량 결정

I(Integral) : 오차를 적분한 값, 목표에 완전히 수렴하지 못하는 미세 오차 제거

D(Derivative) : 오차의 미분, 변화율에 따라 제동을 걸어주는 역할

I에서 적분할 때, D에서 미분할 때 주의사항이 1가지 씩 있음.

- 그래서 PID가 뭐임?

[이미지: 시간에 따른 시스템 응답 그래프]
시간에 따른 시스템 응답 그래프인데,

0\~50%응답까지의 시간이 td delay time이고,

10\~90%응답까지 걸리는 시간이 Rise time이고,

목표치 1.00을 초과해서 overshoot 했을 때의 최대값을 overshoot A라고 하고 그 때 시간이 Peak time, tmax임.

그 다음 낮아지는게 undershoot라고 함.

그 다음 응답 최고치를 overshoot B라고 함.

그리고 목표치 1.00에서 +- 5% 오차 이내에 처음 들어온 시간이 settling time ts 안정화 시간임.

근데 안정화되었는대도 목표치 1.00이 아니라 살짝 error값이 있을 수 있는데, 그것이 Steady-state error 안정화 오차값임.

임펄스 응답도 있음! 이건 PID에서는 안쓰긴 함.\`

객관적으로 내 프로그램이 더 괜찮다! 를 수치화해서 뭐 rise time 몇프로 감소했다! 이렇게 알려줘야됨.

- 실제로 제어가 어떤식으로 이루어질까?

[이미지: 드론 수평 상태의 모터 CCR 값]
드론이 수평을 유지하고 있고, 내 모터의 CCR 값이 13000이다.

CCR의 범위는 10500에서 21000까지임.

목표도 0이고, 측정값도 0이니까 오차도 0임. CCR에 더하거나 뺄게 없음

- Proportional controller

[이미지: Proportional controller]
P term 에서 보자. 비례하는거 더하고 빼준다는 건데

내가 왼쪽으로 잡아당겨서 각도가 -20도가 되었다고 치면,

초록색 M2,M3는 아래쪽으로 기울어져있으니까 CCR을 기울어진 각도에 Kp 비례 상수 곱한 값을 더해주고, M1,M4는 빼주는건데,

Kp는 왜 곱해주냐면, 20만 더하고 빼면, CCR은 13000인데 변화가 미미함. 그래서 Kp 곱해줌.

근데 이 Kp를 너무 낮게 잡으면 드론에 피드백이 덜 되서 수평을 못맞추고,

너무 높게 잡으면 드론이 너무 많이 feedback되서 불안정함.

그래서 적절한 Kp(p 게인값)값을 찾는게 아주아주 중요함. PID의 핵심인거지.

- Derivative controller

[이미지: Derivative controller]
D term에서 보자. 미분값 변화율

P제어에 의해서 오차가 계속 바뀌는 건데, 각도가 또 너무 빨리 바뀌면 제어가 불안해질 수 있기 때문에 D제어를 이용해 제어함.

D제어는 오차의 변화율 만큼 반대로 제동을 걸어주는 역할을 함.

-20도에서 0도로 복귀하니까 -19도 -18… 이렇게 앞으로 기울어질텐데,

처음에 -20도였다가 다음 PID 제어에서 -19도가 되었다고 하면,

변화율 = (현재각도-이전각도)/루프타임 임. 시간만큼 나눠준거

이 시간은 PID 제어의 주기이고, 우리 시스템에서는 1ms

그러면 변화율은 1000. 이거만큼 제동을 걸어줘야되니까

앞에 M1, M4는 p제어와 반대로 증가시켜주고,

뒤에 M2,M3는 감소시켜줌.

근데 1000이 너무 크니까 d 게인값 Kd를 0.5로 잡은거임.

그러면 앞에 모터가 조금 증가하고 뒤에가 조금 감소함.

D가 하는 일이 상태가 급격하게 변할 때 제어가 불안정해질 수 있기 때문에 천천히 변하라고 제동을 걸어주는 역할. 그래서 overshoot가 감소하고 외란에 강해짐.

근데 d 게인이 너무 크게 주면, 각도가 조금만 변해도 제동을 오히려 너무 크게 걸어서 진동이 더 심해짐.

생각해보면, 이 변화율이 시간 분에 각도의 변화니까 이 자체가  각속도임.

ICM20602 이 자이로 센서가 각속도 출력해주니까 그냥 자이로 값 그대로 변화율에 사용하면됨.

D 제어에서 고려해야 될 한가지는 Derivative kick 현상임.

변화율을 구할 때, 각도의 변화율이 아니고, 오차의 변화율을 사용하면 발생하는 현상임.

보통 이 Kd (d게인)은 Kp(p게인)에서 1/2\~1/10정도의 값을 가짐.

- Integral controller

I 제어는 P랑 D처럼 크게크게 제어하는게 아니고, 미세하게 제어하는 term임.

[이미지: Integral controller]
목표 각도와 현재각도를 더해요.

Ki (i 게인)을 곱해주고, 뒤에 모터는 더해주고, 앞에 모터는 빼줌

그러면 앞으로 좀 기울어지겠지? 약간 p랑 비슷한거임.

줄어든 오차를 -5랑 또 더함. 만약에 i 제어해서 -5에서 -2로 줄었으면.

누적으로 더하는 거임. -5-2 = -7

또, 뒤 모터는 더해주고, 앞에 모터는 빼줌.

이제 원래 P제어가 큼지막하게 해주는데, 목표 각도와 가까워지면, P의 값이 줄어들면서, 모터 회전속도가 잘 안나오면서 목표에 수렴을 못함.

그 때 I 제어로 해주는 것임.

오차를 누적하다보니 누적량이 커지면, 제어에 더 안좋게 작용하기도 함.

그래서 I 게인은 d 게인보다도 1/10\~1/100 정도 함.

아까 I 게인에서도 고려할 점이 있다고 했는데, 그게 바로 이 오차누적으로 제어를 방해하는 것임.

그걸 Integral windup이라고 하고, Anti-windup으로 해결함.

- Derivative kick

[이미지: Derivative kick 발생 그래프]
D term에서 아까 오차의 변화율을 쓰면 안되고, 각도의 변화율 각속도를 써야된다고 언급했는데,

오른쪽 위에 두 그래프처럼 위 그래프에서 SP가 목표 값이고, PV가 현실값인데,

목표가 변하면 밑에 제어량을 보면 스파이크가 발생함.

그래서 각도의 변화율을 사용해야만함. 우리는 자이로 각속도 써서 이 오류가 발생하진 않은데,

알아두긴 해야지

- Integral windup

[이미지: Integral windup 그래프]
아까 말했다시피 I제어는 오차 누적을 하기 때문에

오른쪽 그래프처럼 목표가 바뀌고, PV(현실)이 따라갈 때 저 오차까지 누적해버리면,

overshoot도 PD 제어만 한것보다 커지고, undershoot도 커지고 그런 현상이 발생함.

그걸 해결하기 위해서,

1. 적절한 시기에 적분값을 0으로 초기화하던가
2. 적분한 값의 min, max constraint을 걸거나(최대, 최소 적분값 제한)
3. 특정 시기에만 적분 하는 등

의 해결방법이 있는데, 이 분은 2번째 방법을 씀.

적절한 시기에 적분을 만져도 되지만, 이러면 그 시기를 잘못 잡으면 제어가 더 힘들어질 수 있기 때문에 잘 안씀.

I term을 아예 안쓰기도 한다네요.

- Academic analysis vs Manual tuning

[이미지: Academic analysis vs Manual tuning]
원래 수학적 모델같은 거 다 계산해서 모델링 해야되는 것.

이 사람이 무게중심 맞추는 장치를 개발했다네요.

수학적 모델링 공부 하고 싶음.

우리는 실험을 통해 pid gain을 맞추는 Manual tuning을 사용.

Manual tuning은 수학적 모델링이 필요없이 실시간으로 gain을 맞추는 거임.

- PID gain tuning method - Manual tuning

[이미지: PID gain tuning method - Manual tuning]
이게 P, D, I 게인이 전부 독립적으로 작용하면, 게인을 찾기 쉬울텐데

P 정해놓고, D 맞추면 P도 바꿔야되는 과정이 필요해서 게인 찾기가 처음 하는 사람들은 너무 힘듬.

- 3-Axis PID Control

[이미지: 3-Axis PID Control]
3개의 축의 PID gain을 다 구해서 축 기준으로 더하고 빼줘서 총 PID 제어를 구하는 것을 코딩함.

[https://www.youtube.com/watch?v=IYWzrqLBFpk](https://www.youtube.com/watch?v=IYWzrqLBFpk)

- Pitch-Axis single PID control demonstration

P gain 값이 낮으면, 목표에 수렴을 못해

P gain 을 키우면? 목표값을 기준으로 위아래 진동이 심해짐.

그 진동을 잡으려고, D gain을 키우면? 조그마한 진동이 심해짐.

이게 싱글 PID 제어의 한계임.

Kp : 조종기 오른쪽을 올리면 드론이 앞으로 가려고 하니까 아래쪽 모터가 증가하고, 내리면 위쪽 모터가 증가함.

또, 드론을 앞으로 기울이면, 앞쪽 모터가 증가하고, 뒤로 기울이면 아래쪽 모터가 증가함.

Ki : 조종기 오른쪽을 올리면 오차가 누적되면서 위쪽 모터는 서서히 증가하고, 아래쪽 모터는 서서히 감소한다. 다시 수평을 맞춰도 오차가 누적되어 있으니 이 상태를 유지함.

조종기 오른쪽을 내리면, 감소했던 아래쪽 모터가 점점 증가하고, 증가했던 위쪽 모터는 감소하면서 4개 균형이 점점 맞아감.

드론을 앞으로 기울이면, 앞쪽 모터가 증가하고 뒤쪽 모터는 서서히 감소한다. 다시 수평 맞춰도 상태 유지하다가 드론을 뒤로 기울이면, 감소했던 뒤쪽 모터가 증가하고, 앞쪽 모터는 감소하면서 균형 맞춰짐.

Kd : 제동 역할을 함.

kd는 각도의 변화율을 사용하므로 ( 오차의 변화율 사용하면 안됨!!) 조종기 움직일 때는 모터 변화 없음.

드론 앞으로 기울이면, 제동해야되니까 앞 모터가 더 빨리 돔.

뒤로 기울이면, 뒤 모터가 더 빨리 돔.

드론이 약간 무게가 뒤쪽으로 쏠려있거나 하면, i 게인으로 좀 맞춰줄 수 있음.

- 싱글 pid의 한계

[이미지: 싱글 pid의 한계]
