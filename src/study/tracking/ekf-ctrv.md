---
title: EKF와 CTRV 모델로 객체 추적
summary: 속도와 회전율이 일정하다고 보는 CTRV 모델에 확장 칼만 필터를 적용해 LiDAR 객체를 추적한 코드를, 상태, 예측, 자코비안, 갱신 순서로 정리했습니다.
kind: 적용 기록
source: 자율주행 동아리
project_id: gigacha
group:
order: 50
keywords: EKF, CTRV, 자코비안, 객체 추적, 칼만 게인
---
동아리 추적 노드에서 track마다 들고 있던 필터를 확장 칼만 필터(EKF)로 바꾸고, 운동 모델로 CTRV를 썼습니다. 정지한 물체는 따로 구분해 속도를 0으로 두었습니다.

## CTRV 모델

CTRV(Constant Turn Rate and Velocity)는 물체가 일정한 속도 $v$로, 일정한 회전율 $\dot\psi$로 돈다고 가정합니다. 차가 핸들을 일정하게 꺾은 채 달리면 원호를 그리는 것과 같습니다. 등속 직선 모델보다 회전하는 차량을 잘 따라갑니다.

상태는 6차원입니다.

$$\mathbf{x} = \begin{bmatrix} x & y & z & v & \psi & \dot\psi \end{bmatrix}^\top$$

생성자에서 상태를 0으로 두고, 초기 오차 공분산 $\mathbf{P}$, 프로세스 노이즈 $\mathbf{Q}$, 측정 노이즈 $\mathbf{R}$을 정합니다.

## 예측

```cpp
void predict(double dt) {
  if (!initialized_) return;
  double v = state_(3), yaw = state_(4), yaw_rate = state_(5);

  if (fabs(yaw_rate) > 0.001) {                     // 회전 중: 원호
    state_(0) += (v / yaw_rate) * (sin(yaw + yaw_rate * dt) - sin(yaw));
    state_(1) += (v / yaw_rate) * (-cos(yaw + yaw_rate * dt) + cos(yaw));
  } else {                                          // 거의 직진: 직선
    state_(0) += v * cos(yaw) * dt;
    state_(1) += v * sin(yaw) * dt;
  }
  state_(4) += yaw_rate * dt;                       // z, v, yaw_rate는 그대로
  ...
  P_ = Fj * P_ * Fj.transpose() + Q_;
}
```

회전 중일 때의 위치 예측은 원호를 적분한 식입니다.

$$x' = x + \frac{v}{\dot\psi}\left(\sin(\psi + \dot\psi\,\Delta t) - \sin\psi\right), \qquad y' = y + \frac{v}{\dot\psi}\left(-\cos(\psi + \dot\psi\,\Delta t) + \cos\psi\right)$$

$\dot\psi$가 0에 가까우면 $v/\dot\psi$가 발산하므로, 0.001보다 작을 때는 직선 이동식으로 바꿉니다.

## 자코비안

CTRV 식은 $\psi$에 대해 sin, cos이 들어간 비선형식이라, 공분산을 전파하려면 현재 상태에서 미분한 자코비안 $\mathbf{F}_j$가 필요합니다. 단위 행렬에서 시작해, 위치가 $v$, $\psi$, $\dot\psi$에 따라 변하는 칸만 채웁니다. $\theta' = \psi + \dot\psi\,\Delta t$라 두면 회전 중일 때 $x$ 행은 다음과 같습니다.

| 칸 | 값 |
|---|---|
| $\partial x' / \partial v$ | $\frac{1}{\dot\psi}(\sin\theta' - \sin\psi)$ |
| $\partial x' / \partial \psi$ | $\frac{v}{\dot\psi}(\cos\theta' - \cos\psi)$ |
| $\partial x' / \partial \dot\psi$ | $\frac{v\,\Delta t}{\dot\psi}\cos\theta' - \frac{v}{\dot\psi^2}(\sin\theta' - \sin\psi)$ |

$y$ 행도 같은 방식으로 sin과 cos 자리를 바꿔 채우고, $\partial\psi'/\partial\dot\psi = \Delta t$를 넣습니다. 직진일 때는 $\partial x'/\partial v = \cos\psi\,\Delta t$, $\partial x'/\partial\psi = -v\sin\psi\,\Delta t$처럼 간단해집니다.

그다음 공분산을 $\mathbf{P} \leftarrow \mathbf{F}_j\mathbf{P}\mathbf{F}_j^\top + \mathbf{Q}$로 전파합니다. 예측할수록 불확실성이 커집니다.

## 갱신

detection 상자에서 얻는 측정은 중심 위치와 방향입니다. 측정 행렬 $\mathbf{H}$는 상태에서 측정에 해당하는 성분만 골라냅니다.

$$\mathbf{y} = \mathbf{z} - \mathbf{H}\hat{\mathbf{x}}, \qquad \mathbf{S} = \mathbf{H}\mathbf{P}\mathbf{H}^\top + \mathbf{R}, \qquad \mathbf{K} = \mathbf{P}\mathbf{H}^\top\mathbf{S}^{-1}$$

$$\hat{\mathbf{x}} \leftarrow \hat{\mathbf{x}} + \mathbf{K}\mathbf{y}, \qquad \mathbf{P} \leftarrow (\mathbf{I} - \mathbf{K}\mathbf{H})\mathbf{P}$$

- 잔차 $\mathbf{y}$: 실제 측정과 예측한 측정의 차이
- $\mathbf{S}$: 예측의 불확실성에 센서 노이즈를 더한 것
- 칼만 게인 $\mathbf{K}$: 스칼라로 보면 $P / (P + R)$. 예측이 불확실할수록 측정을 더 믿습니다

yaw 잔차는 $-\pi$에서 $\pi$ 사이로 정규화해야 합니다. 그렇지 않으면 179°와 -179°처럼 실제로는 2° 차이인 값을 358° 차이로 계산해 방향이 튀어 버립니다.

## 정지 물체와 보조 함수

- 정지 물체로 판단되면 속도를 0으로 고정해, 측정 노이즈 때문에 서 있는 물체가 조금씩 움직이는 것처럼 보이지 않게 했습니다.
- `getPosition`, `getVelocity`로 추정값을 꺼내고, `getCovariance`로 공분산을 돌려줍니다. 이 공분산이 [Mahalanobis 거리](../mahalanobis/) 계산에 그대로 쓰입니다.

> 예측이 좋아야 짝이 잘 맞고, 짝이 맞아야 갱신이 제대로 됩니다. EKF와 [Hungarian 알고리즘](../hungarian/)은 매 프레임 한 사이클로 맞물려 돕니다.
