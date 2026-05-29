# gmail-intern-radar

Gmail API의 **readonly scope**로 인턴 공고 메일을 수집·점수화하는 개인 자동화 스크립트입니다.

OAuth 권한 범위, 저장 범위, 관리자 audit 리스크를 먼저 문서로 정리한 뒤 구현했습니다.

## 구성

| 파일 | 역할 |
|---|---|
| `gmail_intern_radar.py` | 메인 — Gmail API 기반 메일 수집·점수화 |
| `llm_classify.py` | LLM 기반 인턴 공고 분류 보조 |
| `gmail_internship_notice_apps_script.js` | Google Apps Script 보조 |
| `daily_career_pipeline.bat` · `list_sessions.bat` | 일일 실행·세션 리스트 |
| `requirements.txt` | Python 의존성 |
| `README_gmail_api.md` | Gmail API OAuth 설정·readonly scope·중단 절차 |
| `README_runner.md` | 실행 가이드 |
| `gmail_internship_notice_automation_plan.md` | 자동화 계획·리스크 체크리스트 |
| `gmail_internship_next_actions.md` | 후속 분류 액션 |
| `internship_tracker_template.md` | 인턴 공고 트래커 템플릿 |

## 보안 원칙

- **`gmail.readonly` scope만** 사용 (메일 수정·삭제 권한 없음)
- 본문 저장하지 않고 **제목·snippet 중심**으로만 처리
- `credentials.json` · `token.json`은 로컬 보관, 작업 종료 후 권한 철회
- 개인 메일 샘플·결과·라벨 파일은 `.gitignore`로 공개 저장소에서 제외
