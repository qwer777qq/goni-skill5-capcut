# 편집계획 JSON

Python 3.10 이상, 외부 패키지 없음. `examples/plan.json`의 복사본을 수정한다.

- `duration`: 최종 타임라인 초. 양수.
- `captions`: `start`, `end`, `text`, `style` 배열. 초 단위의 **최종 타임라인 시간**. `style`은 `normal`, `red`, `green`, `quote`, `handwriting` 중 하나. 일반/강조 자막 겹침은 허용하지 않는다.
- `segments`: 선택. `source_in`, `source_out` 배열. 출력 순서대로 나열한다. 합계 길이는 duration과 1ms 이내로 일치해야 한다. 같은 소스 구간을 오프닝에서 반복하는 것도 가능하다. 이 목록은 CSV로 내보낼 뿐 영상을 자르지 않는다.
- `cues`: 선택. `start`, `end`, `kind`, `text` 배열. kind는 `title`, `guide`, `mask`. 좌표 등은 추가 필드에 기록 가능하며 `edit-plan.json`에 보존된다.
- `style`: 선택. 해상도/바 좌표/폰트 등 현재 영상에서 검증한 설정 객체.

원본 시간의 자막을 넣지 않는다. 소스→최종 시간 매핑은 편집자가 먼저 확정한다. 데이터가 잘못됐으면 도구는 출력 전에 실패한다. 기존 출력 폴더가 있으면 덮어쓰지 않고 실패한다.

출력:

- `captions.srt`: 일반+강조 문구. 스타일은 별도 적용.
- `captions.csv`: 스타일 포함 자막 목록.
- `caption_bar_intervals.csv`: 일반 자막이 실제로 표시되는 구간. 맞닿은 구간만 합침.
- `cuts.csv`: 원본/최종 시간 대응.
- `cues.csv`, `style.json`, `edit-plan.json`: 편집 참고 자료.
- `IMPORT.md`, `caption-bar-1480x88.png`: 적용 안내와 예시 바.

스크립트는 전사·맞춤법 교정·반복 삭제·긴 문장 분할을 추측해서 하지 않는다. 오류 없는 시간 데이터도 실제 발화 싱크와 가독성 검수가 필요하다.
