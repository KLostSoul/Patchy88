# Patchy88

PC-8801, PC Engine CD, FM TOWNS, MS-DOS 게임용 한글 패처의 소스와 사용법을 모아 둔 저장소입니다. 같은 제목이라도 기종에 따라 원본 형식과 패치 방식이 다릅니다.

## 게임별 문서

| 기종 | 게임 및 사용법 | 패처 | 소스 |
|---|---|---|---|
| PC-8801 | [몽환전사 바리스](docs/VALIS1.md) | Patchy88 · IPS | [Python](src/valis1-python/) |
| PC-8801 | [몽환전사 바리스 II](docs/VALIS2.md) | Patchy88 · IPS | [Go](src/valis2-go/) |
| PC-8801 | [Mirrors](docs/MIRRORS.md) | Patchy88 · Mirrors_Kor1.01 | [빌드 안내](src/mirrors-go/README.ko.md) |
| PC Engine CD | [몽환전사 바리스](docs/PATCHYPCE_VALIS.md) | **PatchyPCE v1.0.2** | [빌드 안내](src/patchypce-valis/README.ko.md) |
| FM TOWNS | [Alltynex](docs/PATCHYFM_ALLTYNEX.md) | PatchyFM v1.0 | [빌드 안내](src/patchyfm-alltynex/README.ko.md) |
| FM TOWNS | [誘惑 / Yuuwaku](docs/PATCHYFM_YUUWAKU.md) | PatchyFM_Yuuwaku_v1.02 | [빌드 안내](src/patchyfm-yuuwaku/README_SOURCE.md) |
| MS-DOS | [Dune II: The Battle for Arrakis](docs/PATCHYDOS_DUNE2.md) | PatchyDOS_Dune2_v1.01 | [빌드 안내](src/patchydos-dune2/README_SOURCE.md) |

## PatchyPCE · 몽환전사 바리스

[v1.0.2](docs/PATCHYPCE_VALIS.md) 스테이지 시작점으로 돌아오거나 오른쪽으로 이동할 때 화면 가장자리에 나타나던 세로줄 수정

[v1.0.1](docs/PATCHYPCE_VALIS.md) 내부 스테이지 8·11·13 무한 낙하 버그 수정

일본판 PC Engine CD용 Windows x86·x64 패처입니다. 이 저장소에는 [적용기 소스](src/patchypce-valis/)와 문서만 올립니다. 실행하려면 별도 배포본 `PatchyPCE-Valis-Korean-v102.zip`을 풀고 [패치 적용 절차](docs/PATCHYPCE_VALIS.md#패치-적용)를 따르세요.

## PC-88 IPS 판의 핵심 원리

Patchy88은 전체 파일 SHA-256 하나만으로 호환성을 판정하지 않습니다.

D88은 디스크/섹터 컨테이너이며 패치와 무관한 저장 데이터나 이미지 직렬화 차이 때문에 **전체 D88 SHA-256이 달라도 실제 패치 대상 바이트는 같을 수 있습니다.**

Patchy88은 IPS가 실제로 건드리는 원본 영역의 적용 전/후 SHA-256을 별도로 기록하여 상태를 판정합니다.

```text
D88 / ROM
  │
  ├─ IPS가 건드리지 않는 영역 → 호환성 판정에서 제외
  │
  └─ IPS가 건드리는 영역
       ├─ 원본 상태 해시 일치 → ORIGINAL
       ├─ 패치 결과 해시 일치 → ALREADY_PATCHED
       ├─ 원본/패치 상태 혼재 → PARTIAL
       └─ 어느 쪽도 아님       → INCOMPATIBLE
```

표준 IPS에는 출력 오프셋과 새 데이터/RLE 데이터만 들어 있고 **원본(preimage) 바이트는 포함되지 않습니다.** 따라서 Patchy88은 지원 원본에서 패치 대상 영역의 `before` / `after` SHA-256을 별도로 기록합니다.

자세한 내용은 [검증 구조 문서](docs/VALIDATION.md)를 참조하십시오.

## PC-88 IPS 판의 안전 적용 절차

```text
입력 선택
→ IPS 및 검증 정보 확인
→ 패치 대상 영역 사전검증
→ 상태 판정
→ 원본 백업
→ 임시 결과 생성
→ IPS 적용
→ 패치 대상 영역 사후검증
→ 검증 성공 시에만 (K) 결과 확정
```

상태 판정:

- `ORIGINAL` — 정상 원본, 패치 가능
- `ALREADY_PATCHED` — 이미 정상 패치됨, 재적용 안 함
- `PARTIAL` — 부분 패치 상태, 적용 거부
- `INCOMPATIBLE` — 지원하지 않는 데이터, 적용 거부

`PARTIAL`, `INCOMPATIBLE` 상태에서는 원본 파일을 변경하지 않습니다.

## PC-88 IPS 판의 파일명 검사

Patchy88은 원본 파일명을 호환성 검사 조건으로 사용하지 않습니다.

예를 들어 다음처럼 파일명이 달라도 패치 대상 원본 데이터가 지원 기준과 일치하면 정상 식별할 수 있습니다.

```text
one.d88
two.d88
font.rom
```

## PC-88 IPS 판의 출력과 백업

패치 결과는 기본적으로 확장자 앞에 `(K)`를 붙여 생성합니다.

```text
game.d88
→ game.d88.bak
→ game(K).d88
```

백업 폴더를 따로 만들지 않고 원본과 같은 폴더에 `.bak`을 둡니다. 기존 백업이 있으면 덮어쓰지 않습니다.

```text
game.d88.bak
game.d88.1.bak
game.d88.2.bak
```

## D88 처리 범위

현재 PC-88 IPS 판은 IPS의 **D88 파일 오프셋을 직접 사용**합니다.

- NDC 미사용
- 파일시스템 추출 미사용
- xdelta3 미사용
- 논리 섹터 정규화 미사용
- 현재 지원 원본과 동일/호환되는 D88 직렬화에서 패치 대상 영역이 일치해야 함

논리적으로 같은 섹터 내용이라도 D88 내부 오프셋 배치가 달라지면 안전하게 `INCOMPATIBLE`로 거부할 수 있습니다.

## xdelta 판의 검증

### PatchyPCE — PC Engine CD 몽환전사 바리스

- 원본 CUE의 트랙 모드와 `INDEX 00/01`을 검사하고 분리 BIN 29개를 CUE 순서로 통합합니다. 기준 해시와 일치하는 원본 통합 BIN·CloneCD IMG도 입력으로 사용할 수 있습니다.
- 원본 전체와 한글판 BIN의 크기·MD5·SHA-256을 검사합니다. 적용 후 같은 폴더의 `Valis-Kor-v102.cue`를 엽니다. `Valis-Kor-v102.bin`은 CUE와 함께 두세요.

### Mirrors

- 일본판/영문판 원본 CCD·IMG·SUB를 판별
- 필요한 xdelta를 적용
- 두 판본 모두 동일한 최종 한글판 CCD·IMG·SUB를 생성
- 결과 전체의 크기·MD5·SHA-256 검증
- 검증 실패 시 결과를 확정하지 않음

### PatchyFM Alltynex

```text
사용자 원본 ZIP 선택
→ 원본 ZIP 전체 크기/MD5/SHA-256 검증
→ 동봉 xdelta 및 xdelta3 SHA-256 검증
→ 임시 ISO 생성
→ ISO 전체 크기/MD5/SHA-256 검증
→ 검증 성공 시에만 Alltynex (Kor v1.0).iso 확정
```

원본 ZIP은 수정하지 않습니다. 같은 이름의 기존 ISO가 올바른 결과 해시라면 그대로 인정하고, 해시가 다르면 덮어쓰지 않습니다.

PatchyFM Alltynex v1.0은 실제 원본 ZIP에서 ISO 생성, 결과 검증, 게임 실행까지 확인했습니다.

### PatchyFM Yuuwaku v1.02

```text
원본 IMG/BIN이 있는 폴더 선택
→ 하위 폴더 포함 원본 자동 검색
→ 원본 크기/MD5/SHA-256 검증
→ xdelta 및 xdelta3 검증
→ 임시 BIN 생성/결과 검증
→ 한글판 BIN/CUE 확정
```

v1.02는 `Temptation-Korean-v1.02.bin/.cue`를 생성합니다. CUE·CCD·SUB의 수동 지정은 필요하지 않으며 원본은 수정하지 않습니다. 원본과 동일한 이미지가 여러 개 검색되면 잘못된 폴더에 결과가 생성되는 것을 방지하기 위해 중단합니다. 자세한 내용은 [Yuuwaku 사용법](docs/PATCHYFM_YUUWAKU.md)을 참조하십시오.

### PatchyDOS Dune II

```text
CD 이미지가 있는 폴더 선택
→ 하위 폴더에서 지원 원본 IMG/BIN 자동 검색
→ 원본 크기·MD5·SHA-256 검사
→ 동봉 xdelta 및 xdelta3 무결성 검사
→ 5분 전체 제한 / 90초 무활동 감시하며 임시 BIN 생성
→ 최종 BIN/CUE 전체 해시 검사
→ 검증 후 결과 확정 (실패/취소 시 임시 파일 정리)
```

기존 원본 게임 이미지는 수정하지 않습니다. 최신 v1.01 수정 배포 ZIP은 `PatchyDOS_Dune2_v1.01_WaitDelayFix_Log_NoHeader.zip`이며, 종료 지연 오류 수정, 자동 .log 저장 및 xdelta 파일명 헤더 제거를 포함합니다. 새 xdelta는 결과 BIN 크기/해시까지 변경됐으므로 이전 출력과 혼용할 수 없습니다. [Dune II v1.01 사용법 및 검증값](docs/PATCHYDOS_DUNE2.md)을 참조하십시오.

수정본은 작업 중단과 WaitDelay 오류 보정을 지원합니다. 2026-10-27 교체한 xdelta는 파일명 애플리케이션 헤더가 없는 VCDIFF 형식(0x01)이며 출력 BIN 크기는 16,859,136바이트입니다. 실행할 때마다 실행 파일 옆 `logs/`에 로그를 저장합니다. 쓰기 권한이 없으면 `%APPDATA%`의 사용자 설정 폴더를 사용합니다.

## 저장소 구조

```text
Patchy88/
├─ README.md
├─ LICENSE
├─ NOTICE.md
├─ docs/
│  ├─ VALIS1.md
│  ├─ VALIS2.md
│  ├─ PATCHYPCE_VALIS.md
│  ├─ MIRRORS.md
│  ├─ PATCHYFM_ALLTYNEX.md
│  ├─ PATCHYFM_YUUWAKU.md
│  ├─ PATCHYDOS_DUNE2.md
│  ├─ VALIDATION.md
│  ├─ Valis1_PC88_Validation.md
│  ├─ Valis2_PC88_KOR_Hash_List.md
│  └─ RELEASE_ARTIFACTS.md
├─ patches/
│  └─ README.md
└─ src/
   ├─ valis1-python/
   ├─ valis2-go/
   ├─ mirrors-go/
   ├─ patchypce-valis/
   ├─ patchyfm-alltynex/
   ├─ patchyfm-yuuwaku/
   └─ patchydos-dune2/
```

## 검증과 배포 기록

- [Valis IPS 검증 구조](docs/VALIDATION.md)
- [IPS 파일 식별값](patches/README.md)
- [배포 산출물 기록](docs/RELEASE_ARTIFACTS.md)

## 라이선스 / 파생판 고지

Patchy88은 Pachy98/romtools의 패치 배포 개념에서 출발한 파생 프로그램입니다.

- Original project: 46OkuMen / romtools / Pachy98
- Original repository: https://github.com/46OkuMen/romtools
- Original license: Apache License 2.0

PC-8801용 바리스 두 작품은 D88/ROM에 IPS를 직접 적용하고 패치 영역을 검증합니다. Mirrors·PatchyFM·PatchyDOS는 xdelta3 v3.2.0을 사용합니다. PatchyPCE는 xdelta3 v3.2.2를 사용하며 [적용기·디코더·갈무리 글꼴 라이선스](docs/PATCHYPCE_VALIS.md#배포-zip에-포함된-라이선스)를 배포 ZIP에 포함합니다.

PatchyFM Alltynex가 생성하는 ISO의 부팅 환경에는 CaptainYS(Soji Yamakawa)의 **FreeTOWNSOS / TSUGARU OS**가 사용됩니다. FreeTOWNSOS의 원 라이선스는 PatchyFM 배포물과 소스 문서에 함께 포함합니다.

자세한 변경 고지는 [NOTICE.md](NOTICE.md)를 참조하십시오.

## 저작권 관련

이 저장소와 배포물은 **원본 게임 디스크 이미지, 원본 KANJI ROM, 원본 게임 ZIP, 패치 완료 전체 게임 이미지/ISO**를 제공하지 않습니다.

사용자는 적법하게 준비한 원본을 사용해야 합니다.
