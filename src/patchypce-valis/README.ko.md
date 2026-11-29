# patchyPCE — PC Engine CD 《몽환전사 바리스》

Patchy88의 [Mirrors용 Go 적용기](https://github.com/KLostSoul/Patchy88/tree/5e54cad17bab5ed08357518f6cb4fdc99b29e577/src/mirrors-go)를 바탕으로 수정했다. 일본판 CUE와 분리 BIN 29개를 인식하고, CUE 순서대로 임시 통합 BIN을 만들어 xdelta를 적용한다. 검증된 원본 단일 BIN 또는 CloneCD IMG도 입력으로 사용할 수 있다.

## 소스 빌드

1. Go 1.23 이상과 Windows SDK의 `mt.exe`를 준비한다.
2. 이 폴더에서 `./build_windows.ps1 -Mt 'C:/path/to/mt.exe'`를 실행한다. 저장소 루트의 `patchyPCE/`에 `patchyPCE-x86.exe`와 `patchyPCE-x64.exe`가 생성된다.
3. 실행에는 프로그램 옆 `assets/`의 `Valis-Korean.json`, `patches/Valis-Korean.xdelta`, `extras/Valis-Korean.cue`, `xdelta3.exe`(x86), `xdelta3-x64.exe`가 필요하다. 이 파일들은 소스 트리 밖에서 준비한다.

`build_patch.py`는 현지화 작업 트리에서 소유한 원본과 완성판의 분리 CUE/BIN을 사용해 통합 이미지, 차분, 실행 자산을 만드는 도구다. 필요한 원본·완성판 CUE 경로와 [xdelta3 3.2.2](https://github.com/jmacd/xdelta/releases/tag/v3.2.2)의 x86/x64 디렉터리 경로는 스크립트 상단 및 `main()`에 정의돼 있다.

패처는 원본과 출력의 MD5·SHA-256과 파일 크기를 대조한다. 분리 BIN은 2,352바이트 섹터 단위로 읽고 CUE의 트랙 모드와 INDEX 00/01을 검사한다. 출력은 검증이 끝난 뒤 `Valis-Korean.bin`과 `Valis-Korean.cue`로 확정한다.

Apache License 2.0. 원본 Patchy88 코드를 PC Engine CD 단일 BIN 입력·출력과 분리 트랙 자동 통합에 맞춰 수정했다.
