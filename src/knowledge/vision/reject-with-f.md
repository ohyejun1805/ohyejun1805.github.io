---
title: FeatureTracker: rejectWithF 함수
kind: 코드 해설
source: 학부연구생
project: 학부연구생 드론, VIO 연구
project_id: lab
group: 
order: 20
summary: VINS-Mono FeatureTracker에서 기본 행렬 RANSAC으로 엉뚱하게 튄 특징점을 지우는 함수를 주석으로 해설했습니다.
---
```cpp
//Epipolar Geometry의 fundamental Matrix를 계산, 기하학적 규칙에 맞지않게 엉뚱하게 튄 점들을 삭제
void FeatureTracker::rejectWithF()
{
    if (forw_pts.size() >= 8)
    {
        ROS_DEBUG("FM ransac begins");
        TicToc t_f;
        vector<cv::Point2f> un_cur_pts(cur_pts.size()), un_forw_pts(forw_pts.size());
        //왜곡 펴진 이미지 pts 담을 vector 2개, cur은 이전, forw은 현재
        for (unsigned int i = 0; i < cur_pts.size(); i++)
        {
            Eigen::Vector3d tmp_p;
            m_camera->liftProjective(Eigen::Vector2d(cur_pts[i].x, cur_pts[i].y), tmp_p);
            //카메라 내부 파라미터로 렌즈 왜곡 제거하고, 
            //이 점이 카메라 렌즈를 통과해 들어온 3D공간상의 빛의 궤적(z축 깊이 모르는 3d 벡터)로 변환해줌.
            tmp_p.x() = FOCAL_LENGTH * tmp_p.x() / tmp_p.z() + COL / 2.0;
            tmp_p.y() = FOCAL_LENGTH * tmp_p.y() / tmp_p.z() + ROW / 2.0;
            un_cur_pts[i] = cv::Point2f(tmp_p.x(), tmp_p.y());
            //다시 완벽히 평평한 가상의 카메라로 3D 벡터 투영

            m_camera->liftProjective(Eigen::Vector2d(forw_pts[i].x, forw_pts[i].y), tmp_p);
            tmp_p.x() = FOCAL_LENGTH * tmp_p.x() / tmp_p.z() + COL / 2.0;
            tmp_p.y() = FOCAL_LENGTH * tmp_p.y() / tmp_p.z() + ROW / 2.0;
            un_forw_pts[i] = cv::Point2f(tmp_p.x(), tmp_p.y());
        }

        vector<uchar> status;
        cv::findFundamentalMat(un_cur_pts, un_forw_pts, cv::FM_RANSAC, F_THRESHOLD, 0.99, status);
        int size_a = cur_pts.size();
        reduceVector(prev_pts, status);
        reduceVector(cur_pts, status);
        reduceVector(forw_pts, status);
        reduceVector(cur_un_pts, status);
        reduceVector(ids, status);
        reduceVector(track_cnt, status);
        ROS_DEBUG("FM ransac: %d -> %lu: %f", size_a, forw_pts.size(), 1.0 * forw_pts.size() / size_a);
        ROS_DEBUG("FM ransac costs: %fms", t_f.toc());
    }
}
```

[이미지: 핀홀 카메라 투영 공식]
$$
x' = f \cdot \frac{X}{Z} + c_x
$$

$$
y' = f \cdot \frac{Y}{Z} + c_y
$$

f는 초점거리, cx,cy는 이미지 중심점

3D 좌표를 다시 2D 픽셀로 내리는 핀홀 카메라 투영 공식.

COL/2.0 , ROW/2.0 이 이미지의 정중앙 픽셀좌표를 의미.
