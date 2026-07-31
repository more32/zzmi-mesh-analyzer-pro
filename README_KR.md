# ZZMI Mesh Analyzer Pro

ZZMI/XXMI 기반 모드의 Body, Feet, Boots, Jacket, 액세서리 메쉬를 분석하기 위한 Blender 애드온입니다.

## 주요 기능

- 모든 정점의 로컬/월드 좌표 CSV 출력
- 선택 정점과 선택 영역 바운딩박스 출력
- X/Y/Z 높이 구간별 공간 분석
- 열린 경계 정점 출력
- 버텍스 그룹 및 본 웨이트 출력
- 두 메쉬 사이의 최근접 거리 분석
- 원본과 수정 메쉬 사이의 변형량(Delta) 출력
- 자동 분석용 JSON/CSV 로그 생성

## 추천 사용법

- Body를 선택하고 `Contact Target`에 Boots 또는 Clothing 지정
- 수정 Body를 선택하고 `Reference Mesh`에 원본 Body 지정
- 문제 부위를 Edit Mode에서 선택한 뒤 분석 로그 출력
- 생성된 로그 폴더를 ZIP으로 묶어 비교 분석

## 설치

Blender에서 `Edit > Preferences > Add-ons > Install from Disk`를 열고
`zzmi_mesh_analyzer_pro` 폴더가 들어 있는 ZIP을 설치하세요.
