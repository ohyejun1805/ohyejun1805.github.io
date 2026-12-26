---
title: HiTPR: Point Cloud Place Recognition
kind: 논문
source: 학부연구생
project: 
project_id: 
group: 
order: 10
summary: 점군 장소 인식에 계층형 Transformer를 쓴 HiTPR(ICRA 2022) 논문 리뷰입니다.
---
저자 : 중국 난징대학교 연구원 분들

1. Introduction

- SLAM & LCD

SLAM : Simultaneous Localization And Mapping

내가 돌아다니면서 어디있는지도 알고 mapping도 해주는거.

근데 내가 만약 쭉 돌아서 여기 봤던 데이네? 하는 곳에 왔어. 그러면,

그거를 연결 시켜야겠지? 처음에 찍은거랑 마지막 찍은거랑

그걸.

LCD : Loop Closure Detection

이걸 하기 위해서는 이미지 두개를 가져왔을 때 그거를 정합시키는 과정이 필요함.

Place Recognition Need some Descriptors

이 이미지 정합을 위해서는 이 이미지들의 Descriptors를 알아야함.
