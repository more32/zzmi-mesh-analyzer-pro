# GitHub 업로드 방법

## 가장 쉬운 방법: 웹 업로드

1. GitHub의 `more32/zzmi-mesh-analyzer-pro` 저장소를 연다.
2. `Add file` → `Upload files`를 선택한다.
3. 이 패키지의 `zzmi-mesh-analyzer-pro` 폴더 안의 파일과 폴더를 전부 드래그한다.
4. 커밋 메시지에 `Initial upload of ZZMI Mesh Analyzer Pro`를 입력한다.
5. `Commit changes`를 누른다.

> 주의: 바깥쪽 폴더 자체가 아니라 폴더 안의 `README.md`, `zzmi_mesh_analyzer_pro`, `docs`, `scripts` 등이 저장소 루트에 보여야 한다.

## Git for Windows 사용

1. Git for Windows를 설치한다.
2. 압축을 푼 프로젝트 폴더로 들어간다.
3. `scripts/upload_to_github.bat`를 실행한다.
4. GitHub 로그인 창이 나오면 승인한다.

이미 첫 업로드가 끝난 뒤에는 `scripts/update_github.bat`를 사용한다.

## Blender 설치용 파일

`dist/ZZMI_Mesh_Analyzer_Pro-0.2.0.zip`

Blender에서:

`Edit → Preferences → Add-ons → Install from Disk`

를 통해 설치한다.
