---
title: 딥러닝: 동아리 학습 노트
kind: 개념
source: 자율주행 동아리
project: 
project_id: 
group: 
order: 10
summary: 자율주행 동아리에서 공부한 딥러닝 기초 노트입니다.
---
vision과 deep learning은 밀접한 관련이 있음.

Artificial Neural Networks, Training Algorithm

인공 신경망과 트레이닝 알고리즘에 대해서 알아보자.

- Intro

History

NLP(번역기) → AlphaGo → Camera Filter → Object Detection

AI 가 발달 하려면, 많은 연산량을 요함. → 기계의 고도화 필요 → Dark age 암흑기 생김.

2000~2010년대 : GPU가 개발되고 발전되면서 (코인 채굴..ㅋㅋ) 연산량을 충족시켜서 AI, 딥러닝 정체기 뚫림

- Deep Learning이란?

1. 머신러닝임.
2. 비선형 처리 방식임 : Cascade 사용
3. 인공신경망 : 인공신경망을 굉장히 깊게 쌓아서 기술 고도화

- AI - ML - DL ?

[이미지: Artificial Intelligence 안에 Machine Learning, 그 안에 Deep Learning이 포함된 초록색, 파란색, 노란색 원형 포함 관계도]
AI : 인공적으로 구현한 컴퓨터 프로그래밍, 컴퓨터 시스템 (그냥 코딩도 AI임)

ML : 경험을 통해 자동으로 학습하는 컴퓨터 알고리즘

DL : 여러 비선형 변환기법의 조합으로 높은 수준의 추상화를 시도하는 기계 학습 알고리즘 집합

머신 러닝 중에서도 여러 비선형 변환기법 조합.

- ML이란?

1. 최적화

data로부터 parameter를 설정하는 것.

어떤 목적을 가지고 최적화를 시키냐.

2. 회귀 및 분류 : regression vs classification

regression : continuous output (house price) 집값같이 연속적인 출력 데이터 값

classification : discrete class values (cat vs dog) 구분 할 수 있는 클래스 값, 고양이랑 강아지 분류하는 것.

3. 지도학습과 비지도학습

Supervised Learning(지도학습) : 고양이 라는 label과 고양이 사진인 image라는 한쌍의 데이터들을 계속 학습시켜서 지도시켜 학습하는것

Unsupervised learning (비지도학습) : 반대

4. 기타

Ensemble

Clustering : K-means

XGBoost,SVM

다 뭔지 모르겠음
