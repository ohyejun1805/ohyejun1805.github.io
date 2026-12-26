---
title: ROS 2 입문: 설정, 토픽, 서비스
kind: 강의, 학습 묶음
source: 학부연구생
project: 학부연구생 드론, VIO 연구
project_id: lab
group: 
order: 10
summary: ROS 2 개발 환경 설정, bashrc, 기본 명령, Python 토픽과 서비스 실습을 따라 하며 정리했습니다.
---
## 무작정 따라하는 ROS2-입문

1. 설정

2. bashrc

3. ROS 기초 명령

4. Python 토픽

5. 서비스 클라이언트 다루기

P. ROS 유저를 위한 Python

## 1. 설정

1. Ubuntu 설치 및 설정

완료

2. Terminal & Terminator

- Terminal 종료는 exit
- ctrl + alt + T

ohyejun@ohyejun-550XED : \~\$

@ 뒤에가 pc 이름. 앞에가 사용자 이름

\~ 이 home 경로임.

3. Ubuntu 환경 Terminal 명령어 연습하기

- ROS2를 위한 Ubuntu 환경 설정

- 터미널 사용하기

터미널에 익숙해져야 되는데,

ohyejun@ohyejun-550XED : \~\$ 이거니까

지금 ohyejun이라는 id에 ohyejun-550XED pc이고, \~ 는 home에 있구나 이렇게 이해.

ls : 현재 경로의 파일이나 폴더 목록을 보여줌.

pwd : 현재 경로를 알고 싶으면

clear : 화면 정리

mkdir : 폴더를 만드는 것임.

mkdir test → test라는 폴더가 만들어짐.

rm : 삭제하는 명령

sudo rm -r test : test 폴더를 지워라

sudo : 관리자 권한으로

-r : option값, 폴더를 지우라는 옵션값이 -r

cd: 폴더간 이동 명령

cd Documents : home에 있는 Documents라는 폴더로 이동해라

다시 home으로 이동하려면? 그냥 cd 치고 enter

cd .. 치면 그 전 폴더로 이동

1-5 Jupyter Notebook 설치

jupyter notebook 터미널에 치면 실행됨. 한줄한줄씩 실행 가능

코드 적는 곳도 맞는데, 문서로도 만들 수 있음.

Mark down 문법 이해

[이미지: Jupyter Notebook Markdown 문법 1]
[이미지: Jupyter Notebook Markdown 문법 2]
[이미지: Jupyter Notebook Markdown 문법 3]
[이미지: Jupyter Notebook Markdown 문법 4]
[이미지: Jupyter Notebook Markdown 문법 5]
jupyter notebook 그냥 노트처럼 쓰는거임

근데 위에 code를 Markdown으로 바꾸고 이렇게 입력해야됨.

1-6 VSCode 설치

code 치면 실행됨.

- VS code에서 jupyter notebook

## 2. bashrc

1. sublime text

그 코딩할 때 변수 이름 같은 거 고칠 때 하나 쓱 긁어서 ctrl + D 하면 그 단어가 한꺼번에 선택되서 한꺼번에 고칠 수 있음 (VSCode에서 말하는거임.

2. ROS2 Humble 설치

[이미지: ROS2 Humble /talker와 /listener 노드 및 /chatter 토픽]
/talker라는 애가 /chatter라는 토픽을 보내고 /listener 노드가 구독하고 있다는 뜻

3. bashrc 설정

code \~/.bashrc

bashrc : 터미널을 실행하면 가장 먼저 실행하는 설정들을 보관하는 파일

정확한 파일명은 .bashrc임. 이게 home에 있음.

그래서 code \~/.bashrc 하면, home에 있는 .bashrc를 열어볼 수 있음

여기 제일 마지막 줄에

```bash
echo "ROS2 humble is activated!"
source /opt/ros/humble/setup.bash
```

ROS2 setup.bash를 읽던 source 명령 추가한거임

그냥 터미널 열릴 때마다 이거 넣기 귀찮아서

4. bashrc에서 alias 설정

약간 줄임말 느낌이네 bashrc에 alias 만 하면, 치면 자동으로 실행되게 함.

터미널에 alias 치면 내가 무슨 alias 지정했는지 쭉 나옴.

이제 humble만 터미널에 치면 실행됨

5. ROS_DOMAIN_ID 설정

DDS(Data Distribution Service) 데이터 분산 서비스는 실시간 시스템의 실시간성(real-time), 규모가변성(scalable), 안전성 (dependable), 고성능 (high performance)를 가능하게 하는 Object Management Group(OMG) 표준 Publish/subscribe  네트워크 커뮤니케이션 미들웨어임

## 3. ROS 기초 명령

3-1 Turtlesim 실행하기

ros의 거북이 사랑은 엄청나다.

node의 실행

실행 가능한 최소한의 단위

ros2 run \<PKG Name> \<Node Name> →노드 실행법

ros2 run turtlesim turtlesim_node

착하게 살았으면 파란색, 나쁘면 빨간색 배경에 가운데 거북이가 있다는 전설이\~..

3-2 다시 강조하는 setup.bash

sudo apt install 명령으로 설치한 ros pkg들이 저장된 곳이 어디냐

/opt/ros/humble 이라는 경로임.

/opt/ros/humble/setup.bash를 source로 읽으면

source /opt/ros/humble/setup.bash 하면, 이  경로에 설치되어 있는 ros 명령어들을 쓸 수 있음.

3-3 ROS2 Node

ros2 node info /turtlesim하면, turtlesim의 수신자 subscriber나 publisher들을 볼 수 있음.

3-4 ROS2 Service

[이미지: ROS2 Service Server와 Service Client]
쉽게 말해서 ROS2 Node가 두 개 있는데, Service 하는 Server가 위 Node에 있고, 아래 Node에 그 service를 이용하는 Service Client가 있다고 치자.

이 client가 service server에 뭔가를 request요구하면, Service server 안에서 이걸 처리하고, response(응답)이 있으면 client 보내고, 안 보낼 수도 있음(Null)

ROS Service type

우리가 뭐 c언어 할 때나, python에서는 def로 함수 지정하는데 그 때마다 데이터 타입을 지정해 줬었죠.

ROS도 Service마다 알아야 하는 type이 지정되어 있고, request type이랑 response type도 다를 수 있음.

그 type 을 알려면 어떻게 해야돼? 터미널에

ros2 service type /turtle1/teleport_absolute

/turtle1/teleport_absolute는 그냥 아까 ros2 service list에 있는 service 이름 중 하나고,

이 줄을 터미널에 입력하면 해당되는 service의 알아야되는 type을 알려줌.

/turtle1/teleport_absolute service을 사용하기 위해 알아야 하는 type은

turtlesim/srv/TeleportAbsolute임. 이게 뭔데??

아는 방법은? 원본 소스 보면 됨.

[https://github.com/ros/ros_tutorials/tree/humble/turtlesim](https://github.com/ros/ros_tutorials/tree/humble/turtlesim)

여기 들어가서 srv에 TeleportAbsolute 보면, 타입 있음.

[이미지: TeleportAbsolute 서비스 타입]
자 그러면, Node에 Service Client와 Service server가 request와 response를 주고받을텐데,

이 사이에 srv(service라는 뜻) 에 request와 response의 타입을 알려주는 service definition이라는게 있음.

[이미지: Service definition의 request와 response 타입]
그래서 - - - 이걸 기준으로 위에는 request에 필요한 type들. 아래는 response 해주는 데이터 타입들을 알려주는 것임.

그래서, 이 /turtle1/teleport_absolute 라는 service는 x,y,세타 float 데이터 타입을 request하고 그 응답으로는 아무것도 나오지 않는다 이런 뜻임.

근데 매번, 그때마다 github가서 확인할 순 없잖아\~

서비스 definition을 터미널로 어떻게 확인하지?

ros2 interface show tutlesim/srv/TeleportAbsolute

이렇게 쳐보면 request response type 알려줌.

ros2 단위

kg, sec, m를 씀. mks

각도는 rad 씀.

3-5. ROS2 Service call 1

service를 call 하는 명령 - tab을 적절히 사용하면서 가자.

ros2 service call /turtle1/teleport_absolute turtlesim/srv/TeleportAbsolute “{x: 2, y: 2, theta: 1.57}” 이런식임.

ros2 service call 하고, 그 다음에 \<\<service 이름>>, 그 다음에 \<\<타입>>, “{ }” 안에 request값 넣으면 되는데 x: y: theta: 이렇게 붙여 쓰고, 한 칸 뛰고 값 적고 이렇게 해야됨.

reset 서비스 호출을 위해 서비스 정의 확인

ros2 service type /reset 보면, std_srvs/srv/Empty 비어있음. 타입이 없음

그러면, 걍 ros2 service call /reset std_srvs/srv/Empty {} 하면 제자리로 돌아옴.

자, 순서를 쭉 하면,

ros2 service list 부터 쭉 봐. 어? /reset 하고 싶네? 그러면

ros2 service type /reset 해 . service type 함 보자. 하면 std_srvs/srv/Empty 나오네

ros2 interface show std_srvs/srv/Empty 해서 뭐 넣고 뭐 나와? 를 보면 - - - 밖에 없음. 아무것도 안넣고 아무것도 안나오네?

ros2 service call /reset std_srvs/srv/Empty {} 이렇게만 하면 service call 해서 거북이 제자리로 옴.

3-6 Service call  2

[이미지: ROS2 service list]
service list 를 보면, 그냥 있는 이름도 있고, 앞에 /있는 건 지금 실행중이라는 뜻.

어떤 것들은 turtle1 이름 안에 있고

어떤 것들은 turtlesim 이름 안에 있네

turtle1 이라는 namespace로 거북이 하나 만들어짐.

만약에 spawn으로 거북이 하나 더 만들면, turtle2 라는 namespace service list 추가됨.

3-7 ROS topic

데이터를 주고받는 방법.

topic이랑 message 타입만 알면 어떤 node든지 다 토픽을 받을 수 있음.

ros2 topic list : 토픽 리스트 쭉 나옴

ros2 topic list -t : (t옵션) Data type 과 함께 보고 싶으면

ros2 topic list -v : (v옵션) 발행과 구독 토픽을 나눠서 보고 싶으면

3-8 ROS2 Topic 2

주행 명령을 찾아봅시다 topic list -t

ROS에서는 cmd_vel [geometry_msgs/msg/Twist]

interface show 하면, 데이터 타입에 3차원 벡터 2개 linear, angular 가 있음.

linear는 속도값 x,y,z

angular는 x,y,z 기준에서의  회전 roll, pitch, yaw

ros2 topic pub - -once /turtle1/cmd_vel geometry_msgs/msg/Twist “{linear: {x: 2, y: 0, z: 0}, angular: {x: 0, y: 0, z: 3.6}}”

3-9 ROS2 Action

실시간으로 데이터를 주고받을 수 있는 방법은 service, topic, action 이렇게 3개임.

[이미지: ROS2 Action 구조]
action은 그냥 service랑 topic이 합쳐진 그림.

action client가 있고, action server node가 있는데, client가 goal을 server에 전달하고, result를 server가 client한테 주는건데, 중간에 토픽으로 server가 client한테 feedback을 알려준다.

[이미지: Action client와 server의 goal, result, feedback]
쉽게 말하면 뭐 10,10 으로 가! 하면 client가 server한테 goal을 전달하고, server는 result를 주는데, 그 과정에 feedback으로 뭐 지금 1,1이야 2,2야 이렇게 쭈우욱 알려준대.

[이미지: ROS2 Action interface show]
interface show에서 action 타입을 보면, - - -이게 두개가 있는데, 제일 위에거는 goal type

goal로 theta를 줘라, 가운데 거는 result delta 값으로 결과 알려줌. 마지막꺼는 feedback임.

## 4. Python 토픽

4-1. python으로 topic 구독 해보기

humble 부르고, jupyter notebook 실행하고,

밑에 터미널은 터틀심 실행.

우리는 turtle1이 publish 하고 있는 pose를 sub 할거다.

그러면 토픽 이름이랑 토픽 데이터 타입 알아야됨.

[이미지: Python으로 turtle1의 pose 토픽 구독]
import rclpy as rp

import rclpy : ROS2의 파이썬 기능을 쓰겠다 rclpy(Ros Client Library for Python)의 약자로,  파이썬에서 로봇 코드를 짤 때 가장 기본이 되는 핵심 도구 상자(노드 생성, 통신 등 모든 기능이 여기 들어있음.)

as rp: 쓰기 귀찮으니까 앞으로 rp 라고 할게 alias 별명 짓는거임.

from turtlesim.msg import Pose

from turtlesim.msg : turtlesim의 msg들 중

import pose: pose 데이터만 가지고 들어오겠다.

rp.init()은 초기화

sub_test라는 노드 이름으로 create_node 노드를 만들어라. 그 다음에 test_node라는 변수명으로 저장해라.

무조건 구독은 callback 함수 지정해야됨.

callback(data) 해서 다 출력해줌.

그 다음에 test_node는 구독자가 되어라. 넌 Pose 데이터만 받고, /turtle1/pose turtle1의 pose 위치를 알려주는 토픽을 구독해. 받으면 callback 함수 실행하고, 최신 10개 데이터만 저장해

rp.spin_once(test_node) 하면 한번 돌리는거고,

rp.spin(test_node)하면 계속 돌음.

4-2 토픽을 받는 횟수 제한하기

[이미지: count를 이용한 토픽 구독 횟수 제한]
아까처럼 spin하면 계속 돌잖아.

topic 횟수 제한하기 제일 좋은 방법이 count 도입하는 거지. 0으로 설정하고

callback 함수 안에 global로 cnt 가져와서

하나 더하고 정보 출력하고, 3넘으면 알아서 나오게.

c++은 cnt 전역 변수로 설정했으니까 함수에 바로 가져오고, 수정하기가 가능한데

파이썬은 cnt 전역 변수 설정해도 함수 내에서는 가져오는건 되는데, 수정이 안됨.

그래서 global로 꼭 가져와야됨.

raise Exception : error 를 던져라

4-3 ROS2 topic 발행해보기

[이미지: Python으로 ROS2 Twist 토픽 발행]
이번엔 geometry_msgs.msg의 Twist 데이터만 가져옴.

msg = Twist() 하면, Twist 빈 객체 만들어서 msg에 넣음. 그래서 msg 출력하면 다 0으로 나와잇는거야.

거기에 이제 msg.linear 정보 바꾸고, angular 정보 바꾸고 msg 다시 출력하면 바뀌어서 출력되는거지.

pub=test_node.create_publisher(Twist, ‘/turtle1/cmd_vel’, 10)

pub이라는 변수에 이 publisher를 저장해!

나 이제부터 publish할거다. 거북이한테 명령 내릴거다. twist 데이터(직선/회전 속도 데이터)가 데이터 규격이고, turtle1/cmd_vel이라는 토픽한테 보낸다. 이렇게 데이터 쏘면, 거북이가 움직이는거지.

이것도 count 지정해서 함수 4번 돌게 함.

그다음에 spin하면 끝.

## 5. 서비스 클라이언트 다루기

5-1. ROS2 service client 다루기 1

[이미지: ROS2 service client Python 실습]
rclpy : ros client library for python rp 이름으로 받겠다.

turtlesim.srv에 TeleportAbsolute 데이터 타입을 사용하겠다.

우리는 공식 문서로 공부하려고 노력해야돼.

rp 클래스의 create_node라는 함수로 ‘client_test’라는 node를 만들어서 test_node라는 변수명에 저장하였다.

[이미지: create_node와 서비스 클라이언트 생성]
공식문서 create_client

[이미지: create_client 공식문서]
create_client는 node라는 클래스에서 사용하는 def,

TeleportAbsolute라는 데이터 타입을 쓰는 service 를 쓰겠다.

[이미지: TeleportAbsolute 서비스]
이 service 가 뭐였지? request에 3개 있었고, response는 없고,

[이미지: TeleportAbsolute request와 call_async]
TeleportAbsolute 데이터 타입의 request 3개 변수는 req에 저장하는거고,

cli.call_async(req) req를 client에서 실행해라!

5-2. ROS2 service client 다루기 2

실습 내용

## P. ROS 유저를 위한 Python

P-1. ROS 유저를 위한 Python Class

P-2. 삼각함수 그려보기

[이미지: 삼각함수 그래프]
얘를 그려보자

[이미지: 삼각함수 그래프를 위한 library]
library는 이런거 쓰고,

[이미지: numpy arange를 이용한 정의역 설정]
정의역부터 정합니다.

np.arange(0, 6, 0.01) : numpy arange 는 0부터 6까지 0.01 간격으로 쭉 array 하는거임. 6은 포함 안함.

[이미지: 사인함수 그래프 그리기]
함수 그리려면, 이제 t1=np.arange 해서 0부터 3까지 0.01간격이면, 300개 있고.

y1을 sin(파이*주파수(5)*t1) 해서

plt으로 sin 그리는건데

plt.figure(figsize=(12,6)) : 그림을 그릴 도화지의 크기를 설정합니다. 가로로 12인치, 세로로 6인치

plt.plot(t1, y1) : 실제로 선은 긋는 핵심 함수임. t1을 x축 위치에, y1을 y축 위치에 매칭해서 선을 그리는거임.

plt.grid() : 배경에 격자를 그립니다.

plt.show() : 화면에 출력하는것임.

[이미지: 사인함수 그리기 함수]
이거를 이제 함수로 만든거임.

A가 크기, f는 주파수 b는 이제 bias

P-4. 클래스 만들어보기!

클래스를 이용해서 사인함수를 그려보자

[이미지: DrawSin 클래스와 초기값 지정]
class DrawSin 만들고 처음 함수 def \_ \_ init \_ \_ 로 초기값 지정하는거임.

self가 약간 c++ 생성자 느낌이고, 거기다 이제 amp, freq, bias, ent_time 지정하는거야

[이미지: DrawSin 객체 생성과 초기화]
tmp = DrawSin(1,1,0,3)하면 self가 tmp인거지

그 다음에 이제 tmp. \_ \_ dict \_ \_ 하면 뭐로 초기화됐는지 쭉 알려줌.

[이미지: 클래스의 값 대입 구조]
대충 이런 구조로 값이 대입된다 이런 그림이고,

[이미지: calc_sin 함수]
그 밑에 이제 calc_sin 함수 만들어서 self 넣으면, 처음에 사인함수 그릴때 처럼

t 지점에서 처음부터 ent_time까지 0.01 단위로 하고,

return 으로 함수 계산한 거 나오는거지

[이미지: DrawSin 클래스 사용 예시]
이런식으로 class 사용하는거임.

P-6. class 상속

[이미지: DrawSin을 상속받은 DrawSinusoidal 클래스]
아니 아까 DrawSin class 지정할 때는 class DrawSin : 이렇게 였는데,

cos을 그리는 클래스를 만들고 싶다면, class DrawSinusoidal (DrawSin) : 해서

( ) 안에다가 기본 클래스 넣으면 DrawSinusoidal은 상속 클래스가 되는거임. 그래서 DrawSin 꺼 다 쓸 수 있는거지

P-8. 매서드 오버라이딩

[이미지: DrawSinusoidal2 클래스의 draw_sin 오버라이딩]
그러니까 오버라이딩은 내가 지금 draw_sin이라는 함수를 DrawSin 클래스에다가 정의를 했어요.

근데 내가 뭔가 내용을 더 추가해서 만들고 싶어. 그러면 DrawSinusoidal2라는 클래스를 만들고 DrawSinusoidal 클래스를 상속받아서 여기에 똑같은 이름으로 draw_sin 함수를 만들어서 원래 DrawSin 클래스에 있던 함수를 덮어 씌우는거지. 이걸 오버라이딩이라고 함.

사진에서는 그냥 제목이랑 라벨링하는거 추가한 거임.

P-9. Super의 사용

[이미지: init 오버라이딩과 ts 변수]
이제 init 에다가 ts 라는 변수도 추가해서 설정하고 싶은데,

def \_ \_ init \_ \_ 해서 self.ts = ts 만 추가한 순간 dict 했을 때 ts만 나오죠

이게 나는 추가하고 싶은데, 함수가 오버라이딩 되면서 ts만 남은거에요. 다른 변수들 없어지고,

[이미지: super()를 이용한 기본 클래스 초기화]
그래서 super().\_ \_ init\_ \_ 해서 기본 클래스 DrawSinusoidal2에 있는 init 변수들을 super로 가져오고

거기다가 ts 를 추가해서 dict 하면 잘 나옵니다.

[이미지: self.ts 설정에 따른 사인함수 그래프]
그래서 이제, calc_sin에 원래 self.t = np.arange(0, self.end_time, 0.01) 이었는데 우리가 self.ts로 변수 지정했으니까 0.01 대신 self.ts를 넣음

self.ts를 0.01로 선언하면 , t 가 완전 조금조금씩 짤라지기 때문에 sin 함수가 되게 매끄럽게 나오는데

self.ts를 0.1같은 걸로 선언하면, t가 투박하게 끊겨서 sin 함수가 뚝뚝 각져서 나옴.
