# 고니 스킬5 · 캡컷 배포판

스킬5의 강의 편집 기술을 **캡컷 데스크톱**에서 적용하기 위한 MD 지침과 Windows 설치 패키지입니다. 얼굴 보호 고정 자막바, 짧은 의미 단위 자막, 컷/음성 보존, 강조, 가림, 제목·썸네일과 납품 검수 기준을 담았습니다.

## 바로 시작

1. [Releases](https://github.com/qwer777qq/goni-skill5-capcut/releases/latest)에서 `Skill5-CapCut-v1.0.1.zip`을 내려받아 **압축을 풉니다**.
2. 폴더의 **`install.cmd`를 더블클릭**합니다. 관리자 권한과 Python 없이 Codex용 스킬을 설치합니다. 기존 `skill5`는 수정하지 않습니다.
3. 새 Codex 채팅에서 원본 영상을 지정하고 아래 요청을 붙여 넣습니다.

```text
$skill5-capcut
이 원본을 스킬5 기준으로 캡컷 데스크톱에서 편집해줘.
얼굴을 피한 고정 자막바, 의미 단위 자막, 필요한 강조와 단계 제목을 적용해줘.
실제 사용 과정을 보존하면서 불필요한 대기만 정리하고 모든 트랙의 싱크를 맞춰줘.
캡컷 연결이 없으면 가져올 SRT·컷 목록·스타일 자료와 적용 안내를 만들어줘.
실제 적용/검수한 범위와 남은 수작업을 구분해서 알려줘.
```

설치 없이 사용할 경우 별도 배포하는 **`Skill5-CapCut-Guide.md`**를 AI에 첨부하고 원본 영상과 함께 요청하면 됩니다. MD를 캡컷 자체에 넣어 실행하는 방식은 아닙니다.

## 설치 위치와 선택 옵션

기본: `%USERPROFILE%\.codex\skills\skill5-capcut` (`CODEX_HOME`이 있으면 그 아래 `skills`). 재설치 시 기존 대상 폴더의 백업을 옆에 만들고 파일 해시를 비교합니다.

Claude Code용:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -Target claude
```

별도 폴더에 시험 설치:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -Destination "C:\작업\skill5-capcut"
```

제거는 설치된 `skill5-capcut` 폴더만 삭제하면 됩니다. 기존 다른 스킬과 캡컷 프로젝트는 별도입니다. 이 설치기는 서명된 EXE가 아닌 내용을 열어볼 수 있는 CMD/PowerShell 스크립트입니다. CapCut 본체, 폰트, 모델, 유료 자산을 설치하지 않습니다.

## 캡컷으로 가져오기

캡컷 공식 도움말 기준: **Captions → Add Captions → SRT 가져오기**. 문구와 시각이 편집 가능한 자막으로 들어갑니다. 고정바·폰트·색·강조·컷·가림은 별도 적용합니다. [공식 안내](https://www.capcut.com/help/how-to-import-subtitles) · [상세 절차](skills/skill5-capcut/references/capcut-workflow.md)

JSON 편집계획이 있다면 Python 3.10 이상에서 다음 보조 도구를 쓸 수 있습니다. 예시는 가상의 8초 타임라인이며 실제 영상 전사가 아닙니다.

```powershell
python -X utf8 skills/skill5-capcut/scripts/export_capcut.py skills/skill5-capcut/examples/plan.json --out sample-output
```

SRT, 스타일별 자막 CSV, 일반 바 표시 구간, 소스/최종 컷 목록, 단계 제목/가림 안내, 스타일 JSON과 예시 자막바 PNG를 만듭니다. 이미 존재하는 출력 폴더는 덮어쓰지 않습니다. [입력 형식](skills/skill5-capcut/references/plan-format.md)

## 확인한 범위

Windows 설치·백업·해시 일치와 변환 도구의 정상/오류 입력을 시험했습니다. **캡컷 앱 내부의 실제 가져오기·프로젝트 재열기·영상 내보내기는 이번 패키지 작업에서 검증하지 않았습니다.** 원클릭 영상 완성 프로그램이나 캡컷 네이티브 프로젝트 생성기가 아닙니다. 자세한 결과는 [검증 기록](VERIFICATION.md)에 있습니다.

사용자 원본·얼굴 사진·프로젝트·계정·API 인증 정보는 포함하지 않습니다. 패키지의 작성 코드와 문서는 MIT 라이선스이며 CapCut·폰트 등에는 각 공급자의 사용 조건이 적용됩니다.
