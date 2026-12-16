# PatchyPCE v1.0.1 — PC Engine CD 《몽환전사 바리스》

[사용법과 검증 해시](../../docs/PATCHYPCE_VALIS.md) · [Patchy88](../../README.md)

Patchy88의 [Mirrors용 Go 적용기](https://github.com/KLostSoul/Patchy88/tree/5e54cad17bab5ed08357518f6cb4fdc99b29e577/src/mirrors-go)를 바탕으로 수정했다. 일본판 CUE와 분리 BIN 29개를 인식하고, CUE 순서대로 임시 통합 BIN을 만들어 xdelta를 적용한다. 검증된 원본 단일 BIN 또는 CloneCD IMG도 입력으로 사용할 수 있다.

## 소스 빌드

1. Go 1.23 이상과 Windows SDK의 `mt.exe`를 준비한다.
2. Windows SDK의 `mt.exe`가 PATH에 등록된 PowerShell에서 이 폴더로 이동해 `./build_windows.ps1 -Mt (Get-Command mt.exe).Source`를 실행한다. 스크립트의 상위 폴더에 실행 파일을 만든다. 이 저장소에서 실행하면 `src/`에 `patchyPCE-x86.exe`와 `patchyPCE-x64.exe`가 생성된다.
3. 실행에는 프로그램 옆 `assets/`의 `Valis-Korean.json`, `patches/Valis-Korean.xdelta`, `extras/Valis-Kor-v101.cue`, `xdelta3.exe`(x86), `xdelta3-x64.exe`가 필요하다. 이 파일들은 소스 트리 밖에서 준비한다. 매니페스트의 `name`은 `Valis-Kor-v101`이며, 출력 BIN과 CUE 이름은 이 값에 확장자를 붙인다.

## 최종판 패키지 생성

패키지 생성에는 [한글판 빌드 프로젝트](https://github.com/KLostSoul/PCE-Valis-Localization-Build)의 `tools/patch.py`와 최종 산출물이 필요하다. 해당 프로젝트의 `patchyPCE/src/`에 이 폴더의 소스를 복사하고, `patchyPCE/`에 두 실행 파일과 배포용 README·라이선스·`assets/`를 준비한다. 배포용 라이선스 세 파일은 [배포 ZIP의 라이선스 목록](../../docs/PATCHYPCE_VALIS.md#배포-zip에-포함된-라이선스)을 참조한다.

한글판 빌드 프로젝트 루트에서 `python -B patchyPCE/src/build_patch.py`를 실행한다. `tools/patch.py`와 같은 방식으로 `img` 아래의 CUE·CCD를 검색한다. 원본이 여러 개이면 `--original`로 하나를 선택한다. 분할 BIN은 CUE 순서대로 임시 통합한다.

`outputs`에 있는 `Valis-Korean-v1.0.1.bin`, 같은 이름의 CUE와 XDELTA가 필요하다. 배포용 원본 전체의 해시, 최종 BIN의 SHA-256과 CUE 트랙 배치를 대조한다. x86·x64 디코더로 차분을 각각 적용해 검증한 뒤 배포 자료와 `PatchyPCE-Valis-Korean-v101.zip`을 갱신한다. 임시 작업 파일은 종료 시 정리한다.

패처는 원본과 출력의 MD5·SHA-256과 파일 크기를 대조한다. 분리 BIN은 2,352바이트 섹터 단위로 읽고 CUE의 트랙 모드와 INDEX 00/01을 검사한다. 출력은 검증이 끝난 뒤 `Valis-Kor-v101.bin`과 `Valis-Kor-v101.cue`로 확정한다.

Apache License 2.0. 원본 Patchy88 코드를 PC Engine CD 단일 BIN 입력·출력과 분리 트랙 자동 통합에 맞춰 수정했다.
