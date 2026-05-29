# 업무용 Gmail 인턴/채용공고 안전 감시 루틴

> 작성일: 2026-04-29  
> 목적: 홍익대 취업진로지원센터 근로 중 업무용 Gmail로 들어오는 인턴·현장실습·추천채용 공고를 **정책 리스크 없이** 빠르게 발견하고, 개인 진로 탐색에 도움되는 형태로 정리한다.  
> 핵심 원칙: 업무용 Gmail에는 승인 없는 Apps Script/API/자동 전달을 붙이지 않는다. Gmail 기본 검색·필터·라벨과 수동 기록을 우선한다.  
> 연결 문서:  
> - `C:\PROGRAMMING\2026_1_SPRING\internship_strategy_3_1_reassessment.md`  
> - `C:\PROGRAMMING\2026_1_SPRING\hongik_coop_internship_research.md`  
> - `C:\Users\dbwns\seoul_youngcareer_internship_it_research.md`

---

## 0. 최종 결론

현재 상황에서는 **업무용 Gmail에 Apps Script를 직접 붙이지 않는다.**

가장 안전하고 실용적인 구조는 다음 3단계다.

| 단계 | 위치 | 방식 | 추천도 | 이유 |
|---|---|---|---:|---|
| 1단계 | 업무용 Gmail | Gmail 검색 북마크·별표·중요표시 | ★★★★★ | 외부 앱 권한 없이 가능, 라벨 생성이 막혀도 가능 |
| 2단계 | 개인 MD/Sheet | 공개 URL·익명화 메타데이터만 수동 기록 | ★★★★★ | 내 진로 판단에 도움, 정보 유출 위험 낮음 |
| 3단계 | 개인 Gmail/공개 채널 | 채용 사이트 알림·Google Alerts·개인 자동화 | ★★★★☆ | 업무메일을 건드리지 않고 자동화 가능 |
| 보류 | 업무용 Gmail | Apps Script/Gmail API/자동 전달 | ★☆☆☆☆ | 관리자 정책·감사·권한 승인 리스크 |

즉, 목표는 “업무 메일을 자동으로 긁기”가 아니라:

> **업무 Gmail 안에서는 빠르게 분류하고, 개인 공간에는 공개 가능한 최소 정보만 옮겨서 내 진로 기준으로 점수화하는 것**

이다.

---

## 1. 왜 Apps Script를 바로 쓰면 안 되는가

Google Apps Script는 Google 계정 권한을 받아 Gmail/Sheets를 자동 조작하는 **클라우드 JavaScript 자동화 도구**다.

```text
Apps Script 프로젝트
  → Gmail 읽기/쓰기 권한 승인
  → Google 서버에서 정기 실행
  → Gmail 검색, 라벨 부여, Sheet 기록 가능
```

개인 Gmail에서는 편하지만, 업무용/학교용 Google Workspace 계정에서는 다음 문제가 생길 수 있다.

- 최초 실행 시 Gmail/Sheets 접근 권한 승인이 필요하다.
- 조직 관리자가 외부 앱/OAuth 권한/App access를 통제할 수 있다.
- Apps Script 실행·권한 승인·사용 내역이 관리자 정책이나 감사 대상이 될 수 있다.
- 업무 메일 본문을 개인 Sheet나 외부 도구에 저장하면 정보 유출 문제가 될 수 있다.
- “몰래 자동화”는 기술 문제가 아니라 계정 정책/근로 윤리 문제가 된다.

따라서 이 문서의 운영 원칙은 다음이다.

```text
업무 Gmail: 검색 북마크/필터/별표/중요표시만 사용. 라벨 생성이 안 되면 라벨은 포기
개인 기록: 공개 URL + 최소 메타데이터만 기록
자동화: 개인 Gmail·공개 채용 채널에서만 수행
업무 계정 자동화: 담당자/관리자 승인 없이는 금지
```

---

## 2. 업무용 Gmail 안에서 끝내는 안전 루틴

### 2.1 매일/격일 10분 루틴

1. Gmail 검색창에서 저장해둔 검색어 실행
2. 새 공고를 훑고 가능하면 별표/중요표시
3. 화면에 보이는 발신자·제목·짧은 스니펫만 로컬 텍스트 파일에 붙여넣기
4. 로컬 점수화 스크립트로 우선순위 확인
5. 괜찮은 공고만 공개 URL을 찾아 개인 기록에 추가
6. 마감 임박 공고는 캘린더/할 일에 직접 등록

권장 주기:

| 주기 | 할 일 |
|---|---|
| 매일 또는 격일 10분 | 최근 공고 검색, 별표/중요표시, 제목/스니펫만 복사 |
| 주 2회 30분 | `지원후보`, `검토필요`, `마감/이번주` 라벨 검토 |
| 주 1회 60분 | 개인 Sheet/MD 점수화, 실제 지원 후보 1~2개 선정 |

---

## 3. Gmail 검색어 세트

Gmail 검색어는 주소창 북마크나 개인 메모에 저장해두고 반복 사용한다.

### 3.1 기본 채용/인턴 공고

```text
newer_than:3d ({인턴 채용 공채 추천채용 현장실습 실습생 신입 모집 취업 intern career hiring recruit})
```

### 3.2 IT/데이터/기획/QA 중심

```text
newer_than:14d ({인턴 채용 모집 공고} {IT 개발 데이터 AI 기획 PM QA 테스트 운영 자동화 SQL Python API 플랫폼})
```

### 3.3 타깃 산업: 삼성/SK/금융/통신/반도체

```text
newer_than:30d ({삼성 SK 하이닉스 SKT 통신 증권 은행 금융 핀테크 반도체 제조} {인턴 채용 신입 모집})
```

### 3.4 마감 임박

```text
newer_than:14d ({마감 접수마감 deadline due closing} {인턴 채용 모집})
```

### 3.5 첨부파일 있는 공고

```text
newer_than:30d has:attachment ({채용 인턴 모집 공고 현장실습})
```

### 3.6 아직 라벨 안 붙인 공고

Gmail 라벨명이 `Job/00_Inbox-Triage`라면 검색에서 라벨 제외를 활용할 수 있다.

```text
newer_than:14d ({인턴 채용 모집 internship hiring}) -label:Job/00_Inbox-Triage
```

주의: Gmail 검색의 라벨 조건은 계정/라벨명 표기 방식에 따라 다르게 동작할 수 있으므로 실제 Gmail에서 테스트하며 조정한다.

---

## 4. Gmail 라벨 설계

> 현재 계정처럼 라벨 생성이 막혀 있으면 이 섹션은 건너뛴다. 라벨 대신 검색어 북마크, 별표, 중요표시, 로컬 점수화 결과 파일을 사용한다.

업무 Gmail 안에서만 라벨을 붙인다. 개인 계정으로 전달하지 않는다.

### 4.1 상태 라벨

```text
Job/00_Inbox-Triage      새로 들어온 채용/인턴 후보
Job/01_High-Priority     바로 봐야 할 고핏 공고
Job/02_Apply-Soon        마감 임박 또는 지원 준비 필요
Job/03_Research          공개 페이지/회사 정보 확인 필요
Job/04_Wait              조건 애매, 보류
Job/05_Applied           지원 완료
Job/06_Interview         면접/전형 진행
Job/07_Closed            마감/부적합/종료
```

### 4.2 직무/방향 라벨

```text
Career-Fit/IT-Dev
Career-Fit/Data-AI
Career-Fit/Product-Planning
Career-Fit/QA-Test
Career-Fit/Ops-Automation
Career-Fit/Finance-IT
Career-Fit/Telecom
Career-Fit/Semiconductor-IT
```

### 4.3 마감 라벨

```text
Deadline/3days
Deadline/ThisWeek
Deadline/Later
```

---

## 4-A. 라벨 생성 불가 모드: 별표/중요표시 설계

현재 화면처럼 새 라벨 생성이 어렵다면, Gmail 안에서는 라벨 대신 **별표와 중요표시**만 쓴다.

| 목적 | Gmail 표시 | 검색어 |
|---|---|---|
| 나중에 다시 볼 공고 | 기본 별표 | `is:starred` |
| 매우 좋아 보이는 공고 | 빨간 별이 가능하면 사용 | `has:red-star` |
| 판단 보류 | 물음표 별표가 가능하면 사용 | `has:purple-question` |
| 처리 완료 | 초록 체크가 가능하면 사용 | `has:green-check` |
| Gmail이 중요하다고 분류 | 중요표시 | `is:important` |

운영 규칙:

1. 검색 북마크로 후보를 찾는다.
2. 좋아 보이면 별표를 찍는다.
3. 별표 찍은 메일의 제목/스니펫만 로컬 텍스트 파일에 붙여넣는다.
4. 로컬 스크립트로 점수화한다.
5. 최종 상태는 Gmail이 아니라 개인 tracker의 `Status`로 관리한다.

주의:

- 별표 색상/아이콘 설정이 안 보이면 기본 별표만 사용한다.
- `has:red-star` 같은 검색어는 해당 별표 아이콘을 실제로 켠 경우에만 의미가 있다.
- 별표는 업무 Gmail 내부 표시일 뿐이며, 개인 기록에는 공개 URL과 내 판단만 남긴다.

---

## 5. Gmail 필터 설계

> 필터 생성이 애매하거나 라벨 적용이 불가능하면 이 섹션도 건너뛴다. 검색어 북마크만으로 운영해도 된다.

라벨 불가 계정에서 필터를 꼭 쓴다면, 가능한 경우에만 **별표 표시** 정도로 제한한다. 자동 전달, 자동 삭제, 자동 보관, 읽음 처리는 사용하지 않는다.

필터는 자동 판단이 아니라 **수동 검토함으로 모으는 용도**로만 쓴다.

### 5.1 채용 후보 수집 필터

검색 조건:

```text
인턴 OR 채용 OR 모집 OR 공고 OR 추천채용 OR 현장실습 OR internship OR recruit OR hiring
```

동작 후보:

- 라벨이 가능하면 기존 라벨 적용
- 라벨이 불가능하면 별표 적용만 고려
- 읽은 상태로 만들지 않음
- 삭제하지 않음
- 자동 전달하지 않음
- 자동 보관하지 않음

### 5.2 마감 임박 필터

검색 조건:

```text
마감 OR 접수마감 OR deadline OR due OR closing
```

동작 후보:

- 별표 적용
- 중요표시가 UI에 보이면 중요표시
- 라벨이 가능할 때만 기존 마감 라벨 적용

### 5.3 타깃 산업 필터

검색 조건:

```text
삼성 OR SK OR 하이닉스 OR SKT OR 통신 OR 증권 OR 은행 OR 금융 OR 반도체
```

동작 후보:

- 별표 적용
- 라벨이 가능할 때만 기존 Research 라벨 적용
- 실제 직무 분류는 개인 tracker에서 관리

---

## 6. 3분 수동 triage 기준

메일을 열었을 때 아래 5개만 빠르게 확인한다.

| 질문 | 판단 |
|---|---|
| 직무가 IT/데이터/기획/QA/운영/AI 자동화 중 하나인가? | 맞으면 계속 |
| 3학년 지원 가능한가? | 4학년/졸업예정자 필수면 감점 |
| 마감이 7일 이내인가? | 임박이면 `Apply-Soon` |
| 공개 채용 URL이 있는가? | 있으면 개인 기록 가능 |
| 내 기존 강점과 연결 가능한가? | 기획/문서화/QA/데이터/AI 활용 |

판단 결과:

| 결과 | 라벨 |
|---|---|
| 바로 관심 있음 | `Job/01_High-Priority` |
| 비교 필요 | `Job/03_Research` |
| 마감 임박 | `Job/02_Apply-Soon` |
| 지금은 낮은 우선순위 | `Job/04_Wait` 또는 라벨 없음 |
| 부적합/마감 | `Job/07_Closed` |

---

## 7. 개인 기록 원칙

업무 메일 본문을 개인 공간에 그대로 복사하지 않는다.

개인 MD/Sheet에는 아래 정도만 기록한다.

| 기록 가능 | 기록 피하기 |
|---|---|
| 회사명 | 업무 메일 본문 전체 |
| 공개 채용 URL | 내부 전달 메일 전문 |
| 포지션명 | 담당자 개인 이메일/전화번호 |
| 마감일 | 비공개 첨부파일 내용 |
| 직무군 | 내부 추천자/비공개 코멘트 |
| 내 점수/판단 | 사내/학교 내부 메모 |

가장 좋은 방식:

1. 업무 Gmail에서 공고 제목/회사명 확인
2. 개인 브라우저에서 공식 채용 페이지 검색
3. 공개 URL만 개인 Sheet/MD에 저장
4. 점수와 액션은 내 말로 기록

---

## 8. 개인 Job Tracker 템플릿

개인 Google Sheet 또는 Markdown에 아래 컬럼을 만든다.

```text
Date Found
Source
Company
Position
Job Type
Public URL
Deadline
Domain
Role Category
Tech/Skill Keywords
Status
Next Action
Next Action Date
Career Fit
Learning Value
Feasibility
Signal Value
Urgency
Total Score
Decision
Notes
```

상태값:

```text
New
Need Research
Apply Soon
Preparing
Applied
Interview
Rejected
Closed
Archived
```

Decision 값:

```text
즉시 지원
주간 리뷰
보류
제외
```

---

## 8.1 로컬 반자동 점수화 도구

라벨 생성이 안 되는 계정에서는 **제목/스니펫을 직접 복사해서 로컬에서 점수화**한다.

도구:

```text
C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\score_pasted_gmail_notices.py
```

입력 파일 예시:

```text
C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\gmail_notice_paste_sample.txt
```

실행 예시:

```powershell
python "C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\score_pasted_gmail_notices.py" "C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\gmail_notice_paste_sample.txt" --md "C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\gmail_notice_score_sample_result.md" --csv "C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\gmail_notice_score_sample_result.csv"
```

이 방식의 장점:

- Gmail 계정에 접근하지 않는다.
- Apps Script/API/OAuth 권한이 필요 없다.
- 업무 메일 본문이 아니라 화면에 보이는 제목/스니펫만 사용한다.
- 점수화 기준을 나중에 쉽게 수정할 수 있다.

주의:

- 본문 전체를 붙여넣지 않는다.
- 첨부파일 내용, 담당자 개인정보, 내부 전달 문구는 넣지 않는다.
- 결과는 1차 우선순위일 뿐이고 최종 판단은 공개 채용 페이지를 보고 한다.

---

## 9. 내 기준 점수표

기존 인턴 전략 문서의 기준을 개인 점수표로 바꾼다.

각 항목 1~5점.

| 항목 | 질문 | 가중 |
|---|---|---:|
| Career Fit | 삼성/SK하이닉스 IT, SKT 통신, 금융 IT, 백엔드/데이터/인프라/기획 탐색과 연결되는가? | x2 |
| Learning Value | SQL/Python/API/테스트/운영/기획문서/협업 경험을 얻는가? | x2 |
| Feasibility | 3학년 1학기 현재 역량과 일정으로 지원 가능한가? | x1 |
| Signal Value | 이력서/면접에서 설명 가능한 결과물로 남는가? | x1 |
| Urgency | 마감이 가까워 지금 처리해야 하는가? | x1 |

계산:

```text
Total = Career Fit*2 + Learning Value*2 + Feasibility + Signal Value + Urgency
```

판단:

| 점수 | 판단 |
|---:|---|
| 18점 이상 | High Priority — 바로 검토/지원 |
| 14~17점 | Research — 공개 페이지 찾아보고 재판단 |
| 10~13점 | Hold — 시간 남으면 검토 |
| 9점 이하 | Archive — 우선순위 낮음 |

---

## 10. 자동 가점/감점 키워드

수동 판단할 때 아래 키워드를 체크한다.

### 가점

| 영역 | 키워드 |
|---|---|
| 핵심 공고 | 인턴, internship, 현장실습, 실습생, 체험형, 추천채용 |
| IT/개발 | IT, 개발, SW, 소프트웨어, 백엔드, API, 시스템, 플랫폼 |
| 데이터 | 데이터, SQL, Python, BI, 대시보드, 리포트, 분석, Tableau, 로그 |
| 기획/PM | 서비스기획, 프로덕트, PM, PO, 요구사항, 화면정의, Figma, 제안서 |
| QA/검증 | QA, 테스트, Test Case, 검증, 품질, BTS, 버그, 자동화 |
| AI/자동화 | AI, LLM, 자동화, Claude, Cursor, 프롬프트, RPA, 업무개선 |
| 도메인 | 금융, 핀테크, 통신, 반도체, 제조, SaaS, 커머스, 게임, 모빌리티, 헬스케어 |

### 감점

| 리스크 | 키워드 |
|---|---|
| 학년 제한 | 4학년, 졸업예정자, 기졸업자, 2027년 2월 졸업 |
| 채용연계 부담 | 채용연계형, 전환형, 정규직 전환, 6개월, 장기현장실습 |
| IT와 거리 | 단순 홍보, 콘텐츠 제작, 카드뉴스, SNS 운영, 총무, 사무보조 |
| 과도한 요구 | 석사, 경력, 3년 이상, 고급, expert |

---

## 11. 공개 채널 자동화는 개인 계정에서

업무 Gmail을 자동화하지 말고, 공개 채용 채널을 개인 계정으로 자동화한다.

추천 채널:

- 기업 공식 채용 페이지
- 원티드, 점핏, 프로그래머스 커리어
- 사람인, 잡코리아, 자소설닷컴, 링커리어, 슈퍼루키
- LinkedIn, Google Alerts
- 학교 공개 취업 공지
- 서울영커리언스, 홍익대 현장실습 공개/로그인 가능 범위

Google Alerts 예시:

```text
"백엔드 인턴" "서울"
"금융 IT 인턴" 개발
"SKT 인턴" 소프트웨어
"삼성전자" "DX" "인턴"
"하이닉스" "IT" "채용"
"통신" "backend" "internship"
"QA 인턴" "테스트" "서울"
"서비스기획 인턴" "IT"
"데이터 분석 인턴" "SQL"
```

---

## 12. 개인 tracker Markdown 템플릿

개인 기록은 공개 URL과 내 판단만 남긴다. 아래 블록을 복사해서 `internship_tracker.md` 같은 파일에 붙이면 된다.

```markdown
# 인턴/채용 공고 Tracker

> 원칙: 업무 Gmail 본문/첨부/담당자 개인정보는 복사하지 않는다. 공개 URL과 내가 직접 요약한 판단만 기록한다.

## 상태값
- New: 새로 발견
- Need Research: 공개 페이지/회사 정보 확인 필요
- Apply Soon: 마감 임박 또는 지원 준비 필요
- Preparing: 자소서/포트폴리오 준비 중
- Applied: 지원 완료
- Interview: 전형 진행
- Closed: 마감/부적합/종료
- Archived: 참고용 보관

## 공고 목록

| Date | Source | Company | Position | Public URL | Deadline | Domain | Role | Score | Status | Next Action |
|---|---|---|---|---|---|---|---|---:|---|---|
| 2026-04-29 | Work Gmail → public search | 예시회사 | 데이터/운영 인턴 | https://... | 2026-05-03 | 금융/플랫폼 | Data/Ops | 18 | Need Research | 공개 JD 읽고 지원 여부 결정 |

## 점수 기록 템플릿

### [회사명] — [포지션]
- 발견일:
- 출처: 업무 Gmail에서 제목 확인 후 공개 URL 검색 / 공개 채용사이트 / 학교 공지
- 공개 URL:
- 마감:
- 직무군: IT / Data / Planning / QA / Ops / AI Automation / 기타
- Career Fit(1~5):
- Learning Value(1~5):
- Feasibility(1~5):
- Signal Value(1~5):
- Urgency(1~5):
- Total:
- 결정: 즉시 지원 / 주간 리뷰 / 보류 / 제외
- 내 요약:
- 다음 행동:
```

---

## 13. 승인 기반 자동화가 필요할 때 체크리스트

수동 루틴이 하루 15~20분 이상 걸리거나, 센터 차원에서 체계화가 필요해지면 그때 승인 기반 자동화를 검토한다.

### 13.1 먼저 확인할 질문

담당자/관리자에게 아래를 명확히 확인해야 한다.

| 질문 | 확인 이유 |
|---|---|
| 업무 Gmail에 Apps Script 사용이 허용되는가? | 조직 정책 위반 방지 |
| Gmail 읽기/라벨 수정/Sheet 기록 중 어디까지 가능한가? | 최소 권한 설정 |
| 저장 위치는 Workspace 내부 Sheet만 가능한가? | 외부 유출 방지 |
| 메일 본문/첨부 저장은 금지인가? | 개인정보·기밀 보호 |
| 외부 이메일 요약 발송은 금지인가? | 자동 전달 리스크 방지 |
| 스크립트 소유자는 개인인가 조직인가? | 퇴사/근로 종료 후 관리 문제 |
| 로그 보관/삭제 주기는 어떻게 할 것인가? | 운영 책임 명확화 |

### 13.2 승인 요청 문구 예시

```text
취업/인턴 공고 메일을 놓치지 않기 위해 Gmail 기본 필터와 라벨을 사용해 1차 분류하고 있습니다.
향후 업무 효율화를 위해 자동화를 검토한다면, Gmail 본문/첨부를 외부로 저장하지 않고 Workspace 내부 Sheet에 회사명·포지션·마감일·공개 URL 등 최소 메타데이터만 기록하는 방식으로 제한하려 합니다.

Apps Script 또는 Gmail API 사용 가능 여부, 허용 권한 범위, 저장 위치, 외부 발송 금지 여부를 확인받고 싶습니다.
승인 전에는 자동화 코드를 실행하지 않겠습니다.
```

### 13.3 승인되더라도 지킬 원칙

- 본문 전체 저장 금지
- 첨부파일 자동 저장 금지
- 개인 Gmail/외부 주소로 요약 발송 금지
- Workspace 내부 Sheet만 사용
- 최소 권한만 사용
- 실행 계정/소유자/트리거/삭제 방법 문서화
- 테스트는 샘플 5~10개로 시작

---

## 14. 권한 철회·중단 체크리스트

개인 Gmail 또는 승인 계정에서 Apps Script를 테스트했다면, 중단할 때 아래를 확인한다.

### Apps Script 중단

1. Apps Script 프로젝트 열기
2. Triggers 메뉴에서 시간 기반 트리거 삭제
3. Google 계정 보안 설정에서 해당 앱 권한 철회
4. 생성된 Sheet 공유 범위 확인
5. 불필요한 Sheet/로그 삭제
6. Gmail 라벨이 불필요하면 수동 삭제

### Gmail 필터 중단

1. Gmail 설정 → 필터 및 차단된 주소
2. 채용 관련 필터 확인
3. 자동 전달/삭제/읽음 처리 여부 확인
4. 불필요한 필터 삭제 또는 라벨만 남김

---

## 15. 공식 근거 메모

리서치에서 확인한 공식 문서 기반 포인트:

- Gmail은 `from:`, `to:`, `subject:`, `newer_than:`, `older_than:`, `OR`, `-`, `label:`, `has:attachment`, `filename:` 같은 검색 연산자를 공식 지원한다.  
  참고: Gmail Search operators — <https://support.google.com/mail/answer/7190>
- Gmail 검색 조건은 필터로 만들어 라벨 적용, 별표, 읽음 처리, 전달 등 동작을 설정할 수 있다. 업무 계정에서는 삭제/전달보다 라벨·별표 중심이 안전하다.  
  참고: Create rules to filter your emails — <https://support.google.com/mail/answer/6579>
- Gmail 자동 전달은 확인 절차가 있고, 업무/학교 Workspace에서는 관리자가 허용 여부를 통제할 수 있다.  
  참고: Automatically forward Gmail messages — <https://support.google.com/mail/answer/10957>  
  참고: Workspace email routing/forwarding admin controls — <https://support.google.com/a/answer/2491924>
- Apps Script는 사용자 데이터 접근 시 OAuth scope 권한 승인이 필요하다.  
  참고: Apps Script Authorization scopes — <https://developers.google.com/apps-script/concepts/scopes>
- Gmail API의 `gmail.readonly`, `gmail.modify`, `gmail.send`, `mail.google.com` 등은 민감/제한 scope로 취급될 수 있다.  
  참고: Gmail API scopes — <https://developers.google.com/workspace/gmail/api/auth/scopes>
- Workspace 관리자는 API controls에서 앱의 Workspace 데이터 접근, OAuth scope, 사용자 수, 접근 상태 등을 관리할 수 있고 OAuth log events도 확인할 수 있다.  
  참고: Control API access — <https://support.google.com/a/answer/7281227>  
  참고: OAuth log events — <https://support.google.com/a/answer/6124308>

---

## 16. 주간 리뷰 루틴

### 매일/격일 10분

- 업무 Gmail에서 저장 검색어 실행
- `Job/00_Inbox-Triage` 확인
- 고핏 후보 라벨링
- 공개 URL이 있는 것만 개인 tracker에 기록

### 주 2회 30분

- `Job/01_High-Priority`, `Job/02_Apply-Soon`, `Job/03_Research` 확인
- 개인 tracker 점수 업데이트
- 마감 7일 이내 공고만 우선순위 재정렬

### 주 1회 60분

- 이번 주 지원 후보 1~2개 선정
- 부족 역량 기록: SQL, API, 테스트, 자소서, 포트폴리오 등
- 다음 주 탐색 키워드 조정

예시 주간 목표:

```text
이번 주 목표
- 금융 IT/QA 공고 2개 조사
- 데이터/운영 인턴 1개 지원
- 백엔드/API 관련 공고 3개 읽고 요구역량 정리
```

---

## 17. 빠른 결정 템플릿

공고를 볼 때 아래 문장으로 바로 판단한다.

```text
이 공고는 [직무군]이고, 내 목표인 [IT/데이터/기획/QA/운영/AI 자동화]와 [높음/중간/낮음]으로 연결된다.
마감은 [날짜]이고, 3학년 지원 가능성은 [높음/중간/낮음]이다.
준비 비용은 [낮음/중간/높음]이다.
따라서 [즉시 지원 / 주간 리뷰 / 보류 / 제외]로 분류한다.
```

예시:

```text
이 공고는 데이터 운영 인턴이고, 내 목표인 데이터/운영/AI 자동화와 높게 연결된다.
마감은 5월 3일이고, 3학년 지원 가능성은 중간이다.
준비 비용은 중간이다.
따라서 주간 리뷰에서 공개 페이지 확인 후 지원 여부를 결정한다.
```

---

## 18. 승인된 경우에만 가능한 자동화 옵션

업무 계정 담당자/관리자에게 명시적으로 승인받은 경우에만 아래를 고려한다.

### Apps Script

- Gmail 검색
- 라벨 부여
- Google Sheet 기록
- 매일/격일 트리거

주의:

- Gmail/Sheets 권한 승인이 필요하다.
- 업무 메일 본문 전체 저장 금지.
- Sheet 공유 범위 최소화.
- 스크립트 소유자와 실행 계정 명확화.

현재 초안 파일:

```text
C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\gmail_internship_notice_apps_script.js
```

이 파일은 개인 Gmail 또는 승인된 업무 계정에서만 사용한다.

### Python/Gmail API

추천하지 않는다. 필요한 경우는 다음뿐이다.

- 관리자가 공식 OAuth 앱 사용을 승인
- 처리 범위와 저장 위치가 문서화됨
- Gmail readonly/modify scope 사용 목적이 명확함
- 로그/토큰/credential 관리가 가능함

개인 프로젝트로 확장하려면 업무 Gmail이 아니라 **개인 Gmail + 공개 채용 채널**로 한다.

---

## 19. 절대 하지 말 것

- 업무 Gmail을 개인 Gmail로 자동 전달
- 업무 메일 본문 전체를 개인 Notion/Sheet/LLM에 붙여넣기
- 비공개 첨부파일을 외부 도구에 업로드
- 승인 없이 Apps Script/Gmail API/브라우저 봇 실행
- 자동 삭제/자동 보관으로 공고를 놓치게 만드는 필터
- 내부 담당자 연락처나 추천자 정보를 개인 기록에 저장
- “관리자에게 안 보이게” 우회하려는 시도
- Gmail URL을 개인 tracker에 그대로 저장하기. 가능하면 공개 채용 URL을 저장한다.

---

## 20. 다음 세션 인계 메모

다음 세션에서 이어갈 때 할 일:

1. 실제 업무 Gmail에서 라벨 구조를 만들 수 있는지 확인
2. 저장 검색어 3~5개를 Gmail 검색창에서 테스트
3. 개인 tracker MD/Sheet 템플릿 생성
4. 최근 공고 5개를 수동으로 점수화해서 기준 튜닝
5. 공개 채용 채널 알림을 개인 Gmail에 설정
6. Apps Script는 업무 계정에서는 보류, 개인/승인 계정에서만 테스트
