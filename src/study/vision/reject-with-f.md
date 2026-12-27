---
title: rejectWithF와 기본 행렬 RANSAC
summary: VINS-Mono가 KLT로 추적한 점 가운데 기하 조건을 어긴 점을 기본 행렬 RANSAC으로 지우는 과정을 코드로 따라갔습니다.
kind: 코드 읽기
source: 학부연구생
project_id: lab
group:
order: 20
keywords: 기본 행렬, RANSAC, 핀홀 카메라, VINS-Mono
---
`rejectWithF()`는 VINS-Mono의 특징점 추적기(FeatureTracker)에서 KLT로 따라간 점 가운데 잘못 추적된 점을 지우는 함수입니다. 이전 프레임과 현재 프레임 사이의 기본 행렬(fundamental matrix)을 RANSAC으로 추정하고, 이 행렬과 맞지 않는 점을 이상치(outlier)로 봅니다. 잘못된 대응점이 뒤쪽 최적화에 들어가면 위치 추정 전체가 틀어지므로, 영상 처리 단계에서 미리 걸러 냅니다.

## 핵심 아이디어

### 에피폴라 제약

카메라가 움직이면서 정지한 점을 두 번 찍으면, 두 이미지의 대응점은 에피폴라 제약(epipolar constraint)을 만족합니다. 이전 프레임의 점($\mathbf{x}$)과 현재 프레임의 대응점($\mathbf{x}'$)을 동차 좌표(homogeneous coordinates)로 쓰면 다음 식이 성립합니다.

$$
\mathbf{x}'^{\top} F \, \mathbf{x} = 0
$$

기본 행렬은 3x3 행렬이고, 두 프레임 사이의 회전($R$)과 이동($\mathbf{t}$), 카메라 내부 파라미터 행렬($K$)로 정해집니다.

$$
F = K^{-\top} \, [\mathbf{t}]_{\times} R \, K^{-1}
$$

이전 점에 기본 행렬을 곱한 값($F\mathbf{x}$)은 현재 이미지 위의 직선, 즉 에피폴라 선(epipolar line)입니다. 올바른 대응점은 이 선 위에 놓입니다. 선에서 멀리 떨어진 점은 KLT가 잘못 따라갔거나, 움직이는 물체 위에 있어 카메라 움직임만으로 설명되지 않는 점입니다.

기본 행렬은 크기(scale)와 rank 2 조건을 빼면 자유도가 7이고, 선형으로 풀려면 대응점 8개가 필요합니다(8-point algorithm). OpenCV의 `FM_RANSAC`도 점 8개 이상을 요구하므로, 코드는 대응점이 8개 이상일 때만 실행됩니다.

### RANSAC으로 이상치 고르기

모든 점을 한꺼번에 넣어 기본 행렬을 풀면 틀린 점 몇 개 때문에 결과 전체가 틀어집니다. RANSAC(RANdom SAmple Consensus)은 다음 과정을 반복해 이 문제를 피합니다.

1. 대응점 몇 개를 무작위로 뽑아 기본 행렬 후보를 만듭니다.
2. 나머지 점마다 에피폴라 선까지의 거리를 재고, 임계값(`F_THRESHOLD`) 이내인 점을 inlier로 셉니다.
3. inlier가 가장 많은 후보를 고르고, 그 후보에서 벗어난 점을 outlier로 표시합니다.

반복 횟수는 신뢰도로 정합니다. 신뢰도($p$)가 0.99이면 이상치가 섞이지 않은 표본을 한 번 이상 뽑을 확률이 99%가 되도록 반복합니다. inlier 비율($w$)이 높고 한 번에 뽑는 점 수($s$)가 적을수록 필요한 반복 횟수($N$)가 줄어듭니다.

$$
N = \frac{\log(1 - p)}{\log(1 - w^{s})}
$$

### 가상 핀홀 카메라에 다시 투영하는 이유

> 에피폴라 제약은 왜곡 없는 핀홀 카메라에서만 성립하므로, RANSAC 전에 모든 점을 이상적인 카메라의 픽셀로 옮겨 둡니다.

실제 렌즈는 방사 왜곡(radial distortion) 때문에 직선을 휘게 찍습니다. 원래 픽셀 좌표로 기본 행렬을 구하면 맞는 점도 제약을 벗어나므로, 코드는 점마다 두 단계를 거칩니다.

1. `liftProjective()`: 픽셀 좌표에서 내부 파라미터와 렌즈 왜곡을 걷어 내고, 카메라 중심에서 나가는 3D 광선(ray)으로 바꿉니다. 깊이는 모르므로 방향만 정해집니다.
2. 이 광선을 초점거리와 중심이 고정된 가상의 핀홀 카메라에 다시 투영합니다.

두 번째 단계가 핀홀 투영식입니다. 광선의 성분이 $(X, Y, Z)$ 일 때 가상 카메라의 픽셀 좌표는 다음과 같습니다.

$$
u' = f \cdot \frac{X}{Z} + c_x, \qquad v' = f \cdot \frac{Y}{Z} + c_y
$$

| 식의 기호 | 코드 | 값 |
|---|---|---|
| $X, Y, Z$ | `tmp_p.x()`, `tmp_p.y()`, `tmp_p.z()` | 왜곡을 지운 광선 |
| $f$ | `FOCAL_LENGTH` | 460으로 고정 |
| $c_x$ | `COL / 2.0` | 영상 너비의 절반 |
| $c_y$ | `ROW / 2.0` | 영상 높이의 절반 |

핀홀 모델의 광선은 z 성분이 1이지만, VINS-Mono가 지원하는 등거리(equidistant) 어안 모델은 단위 벡터를 돌려주어 z가 1이 아닙니다. 그래서 카메라 모델과 상관없이 z로 나눠 맞춥니다.

초점거리를 고정하는 이유는 RANSAC 임계값 때문입니다. `F_THRESHOLD`는 픽셀 단위(EuRoC 설정에서 1.0)인데, 카메라마다 초점거리가 다르면 같은 1픽셀도 실제 각도로는 크기가 다릅니다. 모든 점을 초점거리 460의 가상 카메라로 옮기면 1픽셀이 늘 약 1/460 rad(약 0.12도)를 뜻하게 되어, 어떤 렌즈를 쓰든 임계값의 의미가 같아집니다. OpenVINS는 가상 카메라를 만드는 대신, 정규화 좌표에서 임계값을 2픽셀에 해당하는 값(`2.0 / 초점거리`)으로 바꿔 같은 효과를 냅니다.

## 동작 순서

이 함수는 `readImage()`에서 KLT 추적(`cv::calcOpticalFlowPyrLK`)과 영상 경계 검사를 마친 뒤, 새 코너를 뽑기 전에 호출됩니다. 결과를 내보낼 프레임(`PUB_THIS_FRAME`)에서만 실행합니다.

1. 대응점이 8개 미만이면 아무것도 하지 않습니다.
2. 이전 프레임 점(`cur_pts`)과 현재 프레임 점(`forw_pts`)을 모두 왜곡 없는 가상 카메라 좌표로 바꿉니다.
3. `cv::findFundamentalMat()`을 `FM_RANSAC`으로 호출해 점마다 inlier(1)인지 outlier(0)인지 `status`에 받습니다.
4. `reduceVector()`로 status가 0인 점을 모든 배열에서 지웁니다.

`reduceVector()`는 status가 1인 원소만 앞으로 당겨 담고 길이를 줄입니다. 점 좌표, ID, 추적 횟수 배열을 같은 status로 함께 줄이므로 i번째 원소는 계속 같은 특징점을 가리킵니다.

## 코드에서 보기

출처: VINS-Mono `feature_tracker/src/feature_tracker.cpp` (HKUST Aerial Robotics, GPL-3.0), 로그 출력과 시간 측정 줄은 생략

```cpp
void FeatureTracker::rejectWithF()
{
    if (forw_pts.size() >= 8)  // 기본 행렬 RANSAC은 대응점 8개 이상 필요
    {
        vector<cv::Point2f> un_cur_pts(cur_pts.size()), un_forw_pts(forw_pts.size());
        for (unsigned int i = 0; i < cur_pts.size(); i++)
        {
            Eigen::Vector3d tmp_p;
            // 이전 프레임 점: 픽셀 -> 왜곡을 지운 3D 광선 (깊이는 모름)
            m_camera->liftProjective(Eigen::Vector2d(cur_pts[i].x, cur_pts[i].y), tmp_p);
            // 광선을 초점거리 FOCAL_LENGTH, 중심 (COL/2, ROW/2)인 가상 핀홀 카메라에 투영
            tmp_p.x() = FOCAL_LENGTH * tmp_p.x() / tmp_p.z() + COL / 2.0;
            tmp_p.y() = FOCAL_LENGTH * tmp_p.y() / tmp_p.z() + ROW / 2.0;
            un_cur_pts[i] = cv::Point2f(tmp_p.x(), tmp_p.y());

            // 현재 프레임 점도 같은 방법으로 변환
            m_camera->liftProjective(Eigen::Vector2d(forw_pts[i].x, forw_pts[i].y), tmp_p);
            tmp_p.x() = FOCAL_LENGTH * tmp_p.x() / tmp_p.z() + COL / 2.0;
            tmp_p.y() = FOCAL_LENGTH * tmp_p.y() / tmp_p.z() + ROW / 2.0;
            un_forw_pts[i] = cv::Point2f(tmp_p.x(), tmp_p.y());
        }

        // status[i]: 1이면 inlier, 0이면 outlier
        vector<uchar> status;
        cv::findFundamentalMat(un_cur_pts, un_forw_pts, cv::FM_RANSAC, F_THRESHOLD, 0.99, status);

        // outlier를 모든 배열에서 같은 위치로 지워 인덱스를 맞춤
        reduceVector(prev_pts, status);
        reduceVector(cur_pts, status);
        reduceVector(forw_pts, status);
        reduceVector(cur_un_pts, status);
        reduceVector(ids, status);
        reduceVector(track_cnt, status);
    }
}
```

## 공부한 맥락

학부연구생으로 드론 VIO를 공부하며 VINS-Mono 논문을 읽고, 영상 처리 단계의 이상치 제거가 코드에서 어떻게 구현되는지 따라가며 주석을 달았습니다. 특히 RANSAC 전에 왜곡을 지우고 가상 카메라에 다시 투영하는 부분을 핀홀 투영식과 맞춰 보았습니다.

## 정리

- 대응점이 8개 이상일 때만 기본 행렬 RANSAC을 돌립니다.
- 에피폴라 제약은 핀홀 모델을 전제로 하므로 먼저 렌즈 왜곡을 지웁니다.
- 초점거리 460의 가상 카메라로 다시 투영해 픽셀 임계값의 의미를 카메라와 무관하게 만듭니다.
- 에피폴라 선에서 임계값보다 먼 점은 잘못 추적됐거나 움직이는 물체 위의 점으로 보고 지웁니다.
- 지울 때는 모든 배열을 같은 status로 줄여 인덱스를 맞춥니다.
