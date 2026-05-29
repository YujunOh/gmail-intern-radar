# Daily Runner — claude CLI 없이 sweep 돌리기

## 가장 빠른 사용법

**`run_my_fit.bat` 더블클릭** — 끝. cmd 창 떠서 25~30분 후 자동으로 결과 폴더 열림.

또는 PowerShell:

```powershell
cd "C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로"
./run_my_fit.ps1
```

## 옵션 (PowerShell만)

| 인자 | 기본 | 설명 |
|---|---|---|
| `-Days` | 60 | 최근 N일 윈도우 |
| `-MaxPerLabel` | 500 | 라벨별 메일 fetch 상한 |
| `-Deep` | 80 | 본문 fetch Top N (마감일 추출용) |
| `-Top` | 50 | 리포트 표에 노출할 라벨별 상위 |
| `-Llm` | 20 | LLM 분류 라벨별 상위 |
| `-NoLlm` | off | LLM 끄고 빠른 sweep (10분) |

예:

```powershell
./run_my_fit.ps1 -Days 30 -Llm 10       # 빠르게 (15분)
./run_my_fit.ps1 -Days 365 -Llm 30      # 깊게 (60분+)
./run_my_fit.ps1 -NoLlm                  # LLM 없이 키워드 점수만
```

## 출력

`reports/<오늘날짜>_d60.md` 자동 생성. Obsidian에서 열면 됨.

핵심 섹션:
- **`## 🤖 LLM 재분류 Top`** — Claude Haiku 분류 결과 (fit_score 순). 이게 가장 중요
- `## [공고] 인턴·계약(전환형) Top` — 키워드 점수 기준 표
- `## [추천채용] Top` / `## [홍보] 취업교육·행사 Top`
- `## 패턴 분석` — 회사/도메인/시그널 빈도
- `## 상세 카드` — Top 본문 fetch 결과 (학년·기간·장소·급여·URL)

## Windows Task Scheduler 자동화 (선택)

매주 월요일 09:00 자동 실행:

1. `taskschd.msc` 실행
2. **작업 만들기** → 이름: `Gmail Intern Radar Weekly`
3. **트리거** → 매주, 월요일, 09:00
4. **작업** → 프로그램 시작
   - 프로그램: `cmd.exe`
   - 인수: `/c "C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\run_my_fit.bat"`
   - 시작 위치: `C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로`
5. **조건** → "전원 켜져있을 때만" 체크 해제 (노트북이면)

→ 매주 월요일 아침 sweep 자동, 결과 폴더 자동 열림.

## 문제 해결

| 증상 | 원인 / 해결 |
|---|---|
| `credentials.json 없음` | GCP 콘솔 OAuth Desktop Client JSON 다운로드 → 이 폴더에 저장 (README_gmail_api.md) |
| `OAuth 인증창 매번 뜸` | `token.json`이 폴더에 있는지 확인. 없으면 첫 실행 시 자동 생성 |
| `claude CLI not found` | `claude --version` 확인. Max plan 설치된 claude code가 PATH에 있어야 LLM 작동 |
| `LLM 일부 실패 (예: 26/30 ok)` | JSON 파싱 실패 또는 timeout. 정상 동작 범위 (5-15% 실패율) |
| `한국어 콘솔 깨짐` | cmd 창 인코딩 (`chcp 65001`로 UTF-8 변경). 파일 자체는 정상 |
| sweep 너무 느림 | `-Days 30 -Llm 10`으로 축소. 또는 `-NoLlm`으로 키워드만 |

## 모든 sweep 옵션 (raw command)

```bash
python gmail_intern_radar.py \
    --days 60                           # 최근 60일
    --max-per-label 500                 # 라벨별 fetch 상한
    --deep 80                           # 본문 fetch Top 80
    --top 50                            # 리포트 노출 Top 50
    --llm 20                            # LLM 분류 Top 20/라벨
    --query "(키워드 OR 키워드)"          # 일회용 쿼리 (옵션)
    --query-name "slug"                 # 일회용 파일명
    --include-regular                   # 정규직 라벨 포함
    --no-patterns                       # 패턴 분석 끄기
```
