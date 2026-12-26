---
title: EKF와 CTRV 모델: LiDAR 객체 추적
kind: 적용 기록
source: 자율주행 동아리
project: 자율주행 동아리 LiDAR 인지
project_id: gigacha
group: 
order: 50
summary: 속도와 회전율이 일정하다고 보는 CTRV 모델에 확장 칼만 필터를 적용해 LiDAR 객체를 추적하고, 동적 물체와 정적 물체를 구분한 기록입니다.
---
원래 트래킹 코드에서 확장 칼만 필터를 적용하고, 동적 물체와 정적 물체를 구분해서 트래킹함.

- CTRV model (Constant Turn Rate and Velocity Model)

속도 v 와 핸들을 꺾는 정도 Turn Rate가 일정하다고 가정하고 위치를 예측하는 모델.

class ExtendedKalmanFilter 지정

- ExtendKalmanFilter() 생성자 초기화 단계

state_ vector : x, y, z, v, yaw, yaw_rate (6차원임) 다 0.

[이미지: state_ vector 초기화]
P_ 행렬 (초기 예측 오차 공분산)

[이미지: P_ 행렬 초기화]
Q_ 행렬 (프로세스 노이즈 공분산)

[이미지: Q_ 행렬 초기화]
R_행렬 (관측 노이즈 공분산)

[이미지: R_행렬 초기화]
그다음 초기화 함수 선언

[이미지: 초기화 함수]
정지물체 속도 0 set

[이미지: 정지물체 속도 설정]
void predict (double dt) 단위 시간마다 예측하는 함수

```cpp
    void predict(double dt)
    {
        if (!initialized_) return;
        //초기화 안되었을 시 반환

        double v = state_(3);
        double yaw = state_(4);
        double yaw_rate = state_(5);

        // 1. 상태 예측 (CTRV 모델)
        if (fabs(yaw_rate) > 0.001) {
            state_(0) += (v / yaw_rate) * (sin(yaw + yaw_rate * dt) - sin(yaw));
            state_(1) += (v / yaw_rate) * (-cos(yaw + yaw_rate * dt) + cos(yaw));
        } else {
            state_(0) += v * cos(yaw) * dt;
            state_(1) += v * sin(yaw) * dt;
        }
        // z는 등속 유지 (state_(2) += 0)
        state_(4) += yaw_rate * dt;

        // 2. 자코비안 F 계산
        Eigen::MatrixXd Fj = Eigen::MatrixXd::Identity(6, 6);
        if (fabs(yaw_rate) > 0.001) {
            double theta_new = yaw + yaw_rate * dt;
            Fj(0, 3) = (1/yaw_rate) * (sin(theta_new) - sin(yaw));
            Fj(0, 4) = (v/yaw_rate) * (cos(theta_new) - cos(yaw));
            Fj(0, 5) = (dt*v/yaw_rate)*cos(theta_new) - (v/pow(yaw_rate,2))*(sin(theta_new)-sin(yaw));
            Fj(1, 3) = (1/yaw_rate) * (-cos(theta_new) + cos(yaw));
            Fj(1, 4) = (v/yaw_rate) * (sin(theta_new) - sin(yaw));
            Fj(1, 5) = (dt*v/yaw_rate)*sin(theta_new) - (v/pow(yaw_rate,2))*(-cos(theta_new)+cos(yaw));
        } else {
            Fj(0, 3) = cos(yaw) * dt;
            Fj(0, 4) = -v * sin(yaw) * dt;
            Fj(1, 3) = sin(yaw) * dt;
            Fj(1, 4) = v * cos(yaw) * dt;
        }
        Fj(4, 5) = dt;

        // 3. 공분산 예측
        P_ = Fj * P_ * Fj.transpose() + Q_;
    }
```

inital 안되어 있으면 반환,

yaw_rate 각속도가 조금이라도 있으면 위치 예측

자코비안 Fj 계산. yaw_rate 있을 때 없을때 나눠서!

공분산 예측! $P = Fj*P\_*Fj^T + Q$

P는 불확실성이고, Fj는 변환행렬 Q는 프로세스 노이즈.

update 함수

[이미지: update 함수]
상태 벡터를 측정 벡터로 만들 측정 벡터 z 선언.

잔차 계산 z - H * state : 측정 벡터 z에서 state를 측정벡터로 만들어서 예측값을 빼줌.

$S = H * P\_ * H^T + R$ :  예측 오차 공분산에 센서 노이즈 더한 거 S

칼만게인 계산 $K = P\_ * H^T * S^{-1}$

P_ / P_ + R_ : 내 예측과 센서 오차의 비율이 칼만게인

각도 정규화도 시켜줘야됨.

[이미지: getPosition, getVelocity 및 공분산 관련 함수]
getposition getVelocity 함수 지정해주고,

공분산 return하는 함수, 초기화 되었는지 return하는 함수 지정.

- HungarianAlgorithm 클래스

[이미지: HungarianAlgorithm 클래스]
2차원 벡터 지점, 둘중하나라도 비어있으면 그냥 리턴,

n size, m size 뽑고, 둘 중 더 큰놈. size로 지정.

cost_matrix 다 넣어줘.

그 Munkres 알고리즘으로 assignment 찾고,

for문으로 assignment에 dummy값들은 제외하고, result에 담음. 매칭 안된놈들은 그냥 -1(매칭 안됨)으로 남는거지.

그 밑에는 Munkres 알고리즘 코딩 구조,

최솟값 for문으로 다 빼줌.

assignment에 일단 다 -1 넣어놓고, 매칭 시켜서 true로 넣어주고,\~\~

- class GigachaLidarTracking

[이미지: GigachaLidarTracking 클래스 및 Track struct]
Track struct 및 나머지 변수들 지정.

[이미지: getYawFromQuaternion, getCenter 및 calculateMahalanobisDistance 함수]
getYawFromQuaternion 으로 쿼터니언을 yaw로 바꿔줌. 수식.

getCenter함수도 구하고.

calculateMahalanobisDistance

S = 공분산 위치값만 빼옴.

역행렬 S하면 S로 나누는 것임.

공분산(S)가 크면 불확실하다는 것 → 역행렬은 작음 → 거리를 작게 계산함. → 관대함.

공분산(S)가 작으면 확실하다는 것 → 역행렬은 커짐 → 거리를 크게 뻥튀기함 → 깐깐함.

단순한 거리 sqrt 한게 아니라 S_inv 곱해줌으로써 방향별 가중치를 계산.

- buildCostMatrix 벡터 함수 선언

```cpp
    std::vector<std::vector<double>> buildCostMatrix(const vision_msgs::Detection3DArray& detections)
    {
        std::vector<std::vector<double>> cost_matrix;
        if (tracks_.empty() || detections.detections.empty()) return cost_matrix;
        
        cost_matrix.resize(tracks_.size());
        for (size_t i = 0; i < tracks_.size(); i++)
        {
            cost_matrix[i].resize(detections.detections.size());
            geometry_msgs::Point predicted_pos = tracks_[i].kf.getPosition();
            Eigen::MatrixXd covariance = tracks_[i].kf.getCovariance();
            
            for (size_t j = 0; j < detections.detections.size(); j++)
            {
                geometry_msgs::Point det_center = getCenter(detections.detections[j]);
                double mahal_dist = calculateMahalanobisDistance(predicted_pos, det_center, covariance);
                
                if (mahal_dist > gating_threshold_) cost_matrix[i][j] = 1e6;
                else cost_matrix[i][j] = mahal_dist;
            }
        }
        return cost_matrix;
    }
```

track은 행이고, detection은 열임.

그래서, predicted_pos랑 detection center랑 거리서 cost계산.

- associateDetectionsToTracks 함수 지정

```cpp
    void associateDetectionsToTracks(const vision_msgs::Detection3DArray& detections,
                                     std::vector<int>& matched_tracks,
                                     std::vector<int>& unmatched_detections)
    {
        matched_tracks.clear();
        unmatched_detections.clear();
        
        if (tracks_.empty()) {
            for (size_t i = 0; i < detections.detections.size(); i++) unmatched_detections.push_back(i);
            return;
        }
        if (detections.detections.empty()) {
            matched_tracks.resize(tracks_.size(), -1);
            return;
        }
        
        std::vector<std::vector<double>> cost_matrix = buildCostMatrix(detections);
        matched_tracks = HungarianAlgorithm::solve(cost_matrix);
        
        std::vector<bool> det_matched(detections.detections.size(), false);
        for (size_t i = 0; i < matched_tracks.size(); i++) {
            if (matched_tracks[i] >= 0 && matched_tracks[i] < (int)detections.detections.size()) {
                if (cost_matrix[i][matched_tracks[i]] > max_mahalanobis_distance_) matched_tracks[i] = -1;
                else det_matched[matched_tracks[i]] = true;
            }
        }
        
        for (size_t j = 0; j < detections.detections.size(); j++)
            if (!det_matched[j]) unmatched_detections.push_back(j);
    }
```

track이 empty면 다 unmatch로 해서 push_back

detection이 empty면 matched_tracks. resize 해서 리턴 모든 트랙이 매칭 실패! -1

buildcostmatrix하고, hungarianalgorithm solve 함수 해서 match함.

헝가리안이 매칭했는데, max_mahalanobis_distance보다 거리가 크면, 너네는 짝이 아닌데 억지로 묶여있어! 하고 -1 매칭 취소함.

가까우면 true하는 거고

아예 매칭 안되었으면 unmatched_detection에 push back 하는거고.

- publishMarkers 함수
