# gmail_intern_radar — 업무용 Gmail에서 본인용 인턴/홍보 끌어오기

## 무엇

업무용 careers Gmail의 두 라벨을 **읽기 전용**으로 조회해서, 본인 관심사(IT 인턴 + 부트캠프/설명회/지원사업)에 가중치를 줘서 점수화한 뒤 일일 Markdown 리포트로 저장한다.

- 라벨 1 (인턴): `4. 학생/[공고] 인턴·계약(전환형)`
- 라벨 2 (홍보): `4. 학생/[홍보] 취업교육·행사`
- 점수 룰: `score_pasted_gmail_notices.py`의 POSITIVE/NEGATIVE 그대로 + 홍보 라벨은 부트캠프/설명회/지원사업 가산룰 추가

## 흔적 최소화 설계

- **스코프**: `gmail.readonly` 한 개만. 라벨 변경/메일 이동/삭제 권한 요청 X.
- **저장**: 점수에 쓴 텍스트는 제목+스니펫까지만. 본문 안 가져옴.
- **로컬 파일**: `credentials.json`, `token.json`, `reports/`는 모두 이 폴더에만. `.gitignore`로 보호.
- **서버사이드 흔적**: Gmail API 사용 자체는 워크스페이스 admin audit log에 기록될 수 있음. 정책 확인 필요.

## 설정 (한 번만)

1. **워크스페이스 admin 정책 확인.** `careers@hongik.ac.kr` 같은 공유메일이면 admin이 OAuth 앱 허용 안 했을 수 있음. 막혀있으면 admin consent 필요. 사전에 묻기 어색하면 백업으로 기존 `score_pasted_gmail_notices.py`(붙여넣기 방식) 사용.
2. **GCP 콘솔에서 OAuth 클라이언트 만들기**:
   - https://console.cloud.google.com/ → 새 프로젝트 (예: `gmail-radar-personal`)
   - **API 라이브러리** → "Gmail API" 사용 설정
   - **OAuth 동의 화면** → 외부, 본인 계정만 테스트 사용자로 추가
   - **사용자 인증 정보** → OAuth 클라이언트 ID → 애플리케이션 유형 **데스크톱 앱** → JSON 다운로드
   - 받은 파일을 `C:/PROGRAMMING/2026_1_SPRING/취업지원팀 근로/credentials.json` 으로 저장
3. **Python 의존성 설치**:
   ```powershell
   cd "C:\PROGRAMMING\2026_1_SPRING\취업지원팀 근로"
   pip install -r requirements.txt
   ```

## 실행

```powershell
python gmail_intern_radar.py
```

옵션:

| 플래그 | 기본 | 설명 |
|---|---|---|
| `--intern-label` | `4. 학생/[공고] 인턴·계약(전환형)` | 인턴 라벨 풀패스 |
| `--promo-label` | `4. 학생/[홍보] 취업교육·행사` | 홍보 라벨 풀패스 |
| `--days` | `3` | `newer_than:Nd` 윈도우 |
| `--max-per-label` | `100` | 라벨별 fetch 상한 |
| `--top` | `20` | 라벨별 리포트 노출 상한 |

첫 실행 시 브라우저가 열려 OAuth 인증 요청. 본인 careers 계정으로 로그인 → 권한 허용 → `token.json` 자동 생성. 이후엔 자동 refresh.

## 출력

```
reports/2026-05-22.md
```

라벨별 Top N 표. 컬럼: Grade / Score / Decision / Subject / From / Positives / Negatives.

## 정리할 때

- 작업 끝나면 `token.json` 삭제하면 즉시 refresh token 무효화 (다음 실행 시 재인증 필요).
- 완전 종료하려면 GCP 콘솔에서 OAuth 클라이언트도 삭제. 그러면 admin audit에 남은 권한 부여 기록만 남고 활성 토큰은 0.
