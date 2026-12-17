# PatchyPCE — 몽환전사 바리스 한글 패치 v1.0.2

[Patchy88](../README.md) · [적용기 소스 빌드](../src/patchypce-valis/README.ko.md) · [한글판 빌드 프로젝트](https://github.com/KLostSoul/PCE-Valis-Localization-Build)

[v1.0.2](https://github.com/KLostSoul/PCE-Valis-Localization-Build/commit/59c390049c54b1c73440c91309e80eeb8416bce0) 스테이지 시작점으로 돌아오거나 오른쪽으로 이동할 때 화면 가장자리에 나타나던 세로줄 수정

[v1.0.1](https://github.com/KLostSoul/PCE-Valis-Localization-Build/blob/main/doc/korean-source-structure-map.md#보스방-자동-스크롤-종료) 내부 스테이지 8·11·13 무한 낙하 버그 수정

이 적용기는 아래 표의 **원본 전체 이미지 해시**를 검사합니다. 분리 BIN도 통합한 뒤 같은 기준으로 검사합니다. Track 02만 일치하는 다른 덤프는 적용되지 않습니다. 패치 결과인 `Valis-Kor-v102.bin`의 내용은 최종판 `Valis-Korean-v1.0.2.bin`과 동일합니다. CUE는 적용기에서 사용하는 BIN 파일명에 맞춰 제공됩니다.

## 패치 적용

별도로 준비한 `PatchyPCE-Valis-Korean-v102.zip` 전체를 풀고 Windows 32비트(x86)에서는 `patchyPCE-x86.exe`, Windows 64비트(x64)에서는 `patchyPCE-x64.exe`를 실행합니다.

1. 원본 일본판 CUE와 분리 BIN 29개가 바로 보이는 폴더를 선택합니다. 원본 통합 BIN이나 CloneCD IMG가 있는 폴더도 사용할 수 있습니다.
2. 검사가 끝나면 **한글패치 적용**을 누릅니다. 분리 BIN은 적용기가 CUE 순서대로 임시 통합 BIN을 만들고, 원본 해시를 검증한 뒤 자동으로 패치합니다.
3. 같은 폴더에 생긴 `Valis-Kor-v102.cue`를 에뮬레이터에서 엽니다. CUE와 `Valis-Kor-v102.bin`은 같은 폴더에 둡니다.

## 파일 검증

| 이미지 | 크기 | SHA-256 |
|---|---:|---|
| 원본 일본판 통합 BIN/IMG | 547,199,856 바이트 | `90f4d6d4b654702de0782f1c2b307a809d1a09f67c05bd6002a1bc6ed2884d36` |
| 한글판 통합 BIN | 547,199,856 바이트 | `be5578abecaa1ab24dfe1c223d721e7904d04a79520a41699fe92da4f12b4377` |
| `Valis-Kor-v102.cue` | 1,274 바이트 | `2009f0c21f5e3d80dfb725083148e53cfdc793f41a0ef5accd087d8491bd284e` |

분리 BIN은 파일 안에 들어 있는 프리갭을 포함해 2,352바이트 섹터를 그대로 통합합니다. 결과 CUE는 29개 트랙의 INDEX 00/01을 통합 BIN의 절대 섹터 위치로 기록합니다. 분리 BIN에서 패치할 때는 출력 폴더에 작업용 BIN과 결과 BIN을 위한 여유 공간이 약 1.1 GB 필요합니다. 배포 ZIP에는 적용기, xdelta 차분과 결과 CUE가 들어 있습니다. 원본 디스크 이미지는 별도로 준비해야 합니다.

x86·x64 적용기로 생성한 BIN은 모두 한글판 빌드 프로젝트의 `Valis-Korean-v1.0.2.bin`과 일치했습니다. CUE는 참조하는 BIN 이름이 달라 파일 해시가 다릅니다.

결과 파일이 있는 폴더에서 PowerShell로 해시를 확인할 수 있습니다.

```powershell
Get-FileHash -Algorithm SHA256 Valis-Kor-v102.bin, Valis-Kor-v102.cue
```

## 배포 ZIP에 포함된 라이선스

| 대상 | 라이선스 | 고지 파일 |
|---|---|---|
| [PatchyPCE](../src/patchypce-valis/LICENSE) | Apache License 2.0 | `LICENSE-PatchyPCE.txt` |
| [xdelta3 3.2.2](https://github.com/jmacd/xdelta/releases/tag/v3.2.2) | Apache License 2.0 | `LICENSE-xdelta.txt` |
| [갈무리11 v2.40.4에서 변환한 비트맵 글꼴](https://github.com/KLostSoul/PCE-Valis-Localization-Build/tree/main/Import/font) | SIL Open Font License 1.1 | `LICENSE-Galmuri.txt` |

갈무리11 글꼴 저작권 © 2019–2025 Lee Minseo (quiple@quiple.dev)
