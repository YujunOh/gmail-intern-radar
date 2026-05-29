# 지금 바로 할 일 — 업무 Gmail 인턴 공고 안전 루틴

> 목표: 업무용 Gmail에는 승인 없는 자동화를 붙이지 않고, 오늘부터 공고를 놓치지 않는 최소 루틴을 만든다.

---

## 1. 오늘 30분 세팅 — 라벨 생성 불가 모드

현재 업무 Gmail에서 새 라벨을 만들 수 없으면, 라벨 단계는 건너뛴다. 대신 아래 3개만 한다.

```text
검색어 북마크
별표 또는 중요표시
제목/스니펫 로컬 점수화
```

라벨 대신 별표를 상태값처럼 쓴다.

| 상태 | Gmail 표시 | 다시 찾는 검색어 |
|---|---|---|
| 고핏/바로 확인 | 빨간 별 또는 기본 별표 | `is:starred` 또는 `has:red-star` |
| 판단 보류 | 물음표 별표가 있으면 사용 | `has:purple-question` |
| 처리 완료 | 초록 체크가 있으면 사용 | `has:green-check` |
| Gmail이 중요하다고 본 메일 | 중요표시 | `is:important` |

별표 색상/아이콘이 안 보이면 기본 별표만 써도 된다. 이 경우 상태 구분은 로컬 tracker의 `Status`로 한다.

---

## 1-A. 라벨이 가능할 때만 하는 세팅

### 1단계 — Gmail 라벨 만들기

업무 Gmail에서 아래 라벨을 만든다.

```text
Job/00_Inbox-Triage
Job/01_High-Priority
Job/02_Apply-Soon
Job/03_Research
Job/07_Closed
Career-Fit/Data-AI
Career-Fit/Product-Planning
Career-Fit/QA-Test
Career-Fit/Ops-Automation
Career-Fit/Finance-IT
Career-Fit/Telecom
Career-Fit/Semiconductor-IT
```

처음에는 너무 많이 만들 필요 없다. 최소로 시작하려면 아래 4개만 만든다.

```text
Job/00_Inbox-Triage
Job/01_High-Priority
Job/02_Apply-Soon
Job/03_Research
```

---

---

## 1-B. 라벨이 안 될 때 필수 세팅

### 1단계 — Gmail 검색어 5개 북마크

아래 검색어를 Gmail 검색창에 넣고, 브라우저 북마크로 저장한다. 라벨이 안 되면 이 북마크가 사실상 대시보드 역할을 한다.

#### 기본 공고 검색

```text
newer_than:3d ({인턴 채용 공채 추천채용 현장실습 실습생 신입 모집 취업 intern career hiring recruit})
```

#### IT/데이터/기획/QA 검색

```text
newer_than:14d ({인턴 채용 모집 공고} {IT 개발 데이터 AI 기획 PM QA 테스트 운영 자동화 SQL Python API 플랫폼})
```

#### 마감 임박 검색

```text
newer_than:14d ({마감 접수마감 deadline due closing} {인턴 채용 모집})
```

#### 대기업/금융/통신/반도체 검색

```text
newer_than:30d ({삼성 SK 하이닉스 SKT 통신 증권 은행 금융 핀테크 반도체 제조 현대차 기아} {인턴 채용 신입 모집})
```

#### 제외 후보 줄이기

```text
newer_than:14d ({인턴 채용 모집 공고}) -{카드뉴스 SNS 총무 사무보조 단순홍보}
```

#### 별표/중요 메일 재검토

```text
is:starred newer_than:30d
```

```text
is:important newer_than:14d ({인턴 채용 모집 공고})
```

---

### 2단계 — Gmail 필터는 선택사항

필터도 만들기 애매하면 건너뛰어도 된다. 검색 북마크만으로 충분히 운영 가능하다.

만약 필터 생성이 가능하면, 라벨 적용 대신 **별표 표시** 또는 **중요 표시**만 고려한다.

조건:

```text
인턴 OR 채용 OR 모집 OR 공고 OR 추천채용 OR 현장실습 OR internship OR recruit OR hiring
```

동작 후보:

- 별표 표시
- 중요 표시
- 삭제하지 않기
- 자동 전달하지 않기
- 자동 보관하지 않기
- 읽음 처리하지 않기

필터도 막혀 있으면 전혀 문제 없다. 검색 북마크를 매일 누르는 방식이 더 안전하고 오탐도 적다.

---

### 3단계 — 로컬 점수화 입력 파일 만들기

업무 Gmail에서 공고 목록 화면에 보이는 **발신자 + 제목 + 짧은 스니펫**만 한 줄씩 복사해서 아래 파일에 붙여넣는다.

```text
C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\gmail_notice_paste_sample.txt
```

실제 운영용으로는 새 파일을 만들어도 된다.

```text
C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\gmail_notice_paste_today.txt
```

주의:

- 메일 본문 전체를 붙여넣지 않는다.
- 첨부파일 내용, 담당자 이메일/전화번호, 비공개 내부 문구는 넣지 않는다.
- 화면 리스트에 보이는 수준의 제목/스니펫만 넣는다.

### 4단계 — 로컬 점수화 실행

```powershell
python "C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\score_pasted_gmail_notices.py" "C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\gmail_notice_paste_today.txt" --md "C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\gmail_notice_score_today.md" --csv "C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\gmail_notice_score_today.csv"
```

결과:

- `gmail_notice_score_today.md`: 사람이 보기 좋은 표
- `gmail_notice_score_today.csv`: 엑셀/시트로 열기 좋은 파일

### 5단계 — 개인 tracker 파일 복사

아래 템플릿을 복사해서 실제 기록용 파일을 만든다.

원본:

```text
C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\internship_tracker_template.md
```

추천 실제 파일명:

```text
C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로\internship_tracker_active.md
```

기록 원칙:

- 업무 메일 본문 복사 금지
- 첨부파일 내용 복사 금지
- 담당자 이메일/전화번호 복사 금지
- 공개 채용 URL과 내가 직접 쓴 판단만 기록

---

## 2. 첫 운영: 최근 공고 5개만 테스트

Gmail에서 기본 공고 검색을 실행하고 최근 공고 5개 제목/스니펫만 `gmail_notice_paste_today.txt`에 붙여넣는다. 그 다음 로컬 점수화 스크립트를 실행한다.

각 공고마다 아래처럼 분류한다.

| 상황 | Gmail 라벨 | 개인 tracker 기록 여부 |
|---|---|---|
| IT/데이터/기획/QA/운영과 강하게 맞음 | `Job/01_High-Priority` | 공개 URL 찾은 뒤 기록 |
| 괜찮아 보이지만 확인 필요 | `Job/03_Research` | 회사명/직무/공개 URL만 기록 |
| 마감 7일 이내 | `Job/02_Apply-Soon` | 기록 |
| 4학년/졸업예정자 필수 | `Job/07_Closed` 또는 보류 | 보통 기록 안 함 |
| 단순 홍보/행정/콘텐츠 중심 | 라벨 없음 또는 `Job/07_Closed` | 기록 안 함 |

---

## 3. 점수화는 5개만 해보기

각 항목 1~5점으로 적는다.

```text
Total = Career Fit*2 + Learning Value*2 + Feasibility + Signal Value + Urgency
```

판단:

```text
18점 이상: 바로 검토/지원
14~17점: 공개 페이지 읽고 재판단
10~13점: 보류
9점 이하: 제외
```

처음 5개를 점수화해보면, 네 기준이 너무 빡센지/느슨한지 바로 보인다.

---

## 4. 이번 주 목표

이번 주에는 많이 하지 말고 아래만 한다.

- 업무 Gmail에서 라벨/검색 루틴 만들기
- 최근 공고 5개 점수화
- 공개 채용 URL 있는 공고만 tracker에 기록
- 실제 지원 후보 1~2개만 뽑기
- 부족한 준비물 하나만 정하기: SQL / 자소서 / 포트폴리오 / QA 문서 / API 프로젝트 설명 중 하나

---

## 5. 하지 말 것

- 업무 Gmail에 Apps Script 실행
- 개인 Gmail로 자동 전달
- 업무 메일 본문을 Notion/LLM/개인 Sheet에 붙여넣기
- 비공개 첨부파일 업로드
- 필터로 자동 삭제/자동 보관 설정

---

## 6. 다음 단계

첫 5개 공고를 점수화한 뒤 다음을 판단한다.

1. 공고가 너무 많이 잡히면 검색어를 좁힌다.
2. 공고가 너무 적게 잡히면 검색 기간을 `newer_than:7d`로 늘린다.
3. 실제로 좋은 공고가 잡히면 자소서/지원 전략 문서로 이어간다.
4. 수동 검토가 하루 15분을 넘으면 그때 승인 기반 자동화 가능성을 검토한다.
