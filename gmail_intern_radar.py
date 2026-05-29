"""Gmail API daily report for 본인-관심 인턴/홍보 공고.

- 업무용 Gmail의 두 라벨을 Gmail API로 조회 (읽기 전용).
- score_pasted_gmail_notices.POSITIVE_RULES / NEGATIVE_RULES 재사용해 점수화.
- 홍보 라벨에는 부트캠프/설명회/지원사업 가산룰을 추가 적용.
- 결과를 reports/YYYY-MM-DD.md로 저장.

흔적 최소화 원칙:
- Gmail messages.modify / labels.* 같은 쓰기 권한 요청 X. 읽기 전용 스코프만.
- 본문은 로컬에 저장하지 않음. 점수에 쓴 텍스트는 제목+스니펫까지만.
- credentials.json / token.json은 이 폴더 안에만 보관. .gitignore에 등록됨.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import re
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, cast

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from score_pasted_gmail_notices import (
    NEGATIVE_RULES,
    POSITIVE_RULES,
    Rule,
    decision_from_score,
    find_matches,
    grade_from_score,
)

SCOPES = ("https://www.googleapis.com/auth/gmail.readonly",)
HERE = Path(__file__).resolve().parent
CREDENTIALS_PATH = HERE / "credentials.json"
TOKEN_PATH = HERE / "token.json"
REPORTS_DIR = HERE / "reports"

PROMO_BONUS_RULES: tuple[Rule, ...] = (
    Rule("bootcamp", 3, ("부트캠프", "bootcamp", "교육과정", "교육생", "수료", "캠프")),
    Rule("info_session", 2, ("설명회", "잡페어", "박람회", "세미나", "특강", "토크")),
    Rule("gov_funding", 3, ("지원사업", "창업지원", "예비창업", "K-Startup", "청년", "장학")),
    Rule("cert_or_skill", 2, ("자격증", "토익", "오픽", "코딩테스트", "알고리즘", "포트폴리오")),
)

# 본인 진로 강가산 (2026-05-22): cloud/infra/devops/금융IT/보안/QA자동화
PRIORITY_BOOST_RULES: tuple[Rule, ...] = (
    Rule("cloud_infra", 4, ("Cloud", "클라우드", "AWS", "Azure", "GCP", "Kubernetes", "쿠버네티스", "Docker", "Terraform", "Linux", "리눅스", "Hyper Cloud", "NHN Cloud", "NCP", "Naver Cloud")),
    Rule("devops_sre", 4, ("DevOps", "데브옵스", "SRE", "Site Reliability", "CI/CD", "Jenkins", "GitHub Actions", "ArgoCD", "IaC", "MLOps", "운영 자동화", "운영자동화", "관제")),
    Rule("finance_it", 2, ("증권", "은행", "보험", "카드사", "결제", "Payment", "결제시스템", "트레이딩", "리스크", "신용평가", "금융IT", "금융 IT", "금융 시스템")),
    Rule("finance_public", 4, ("금융공기업", "예금보험공사", "한국거래소", "KRX", "예탁결제원", "KSD", "KOSCOM", "코스콤", "한국자산관리공사", "캠코", "기술보증기금", "신용보증기금", "한국주택금융공사", "수출입은행")),
    Rule("security_it", 3, ("정보보안", "보안 엔지니어", "Security Engineer", "취약점", "정보보호", "Penetration", "Forensic", "SIEM", "EDR", "Zero Trust", "보안관제")),
    Rule("test_automation_plus", 2, ("테스트 자동화", "QA 자동화", "Selenium", "Cypress", "Playwright", "Pytest", "테스트 엔지니어", "Test Engineer")),
    Rule("undergrad_research", 3, ("학부연구생", "URP", "KAIST URP", "Undergraduate Research", "연구실 인턴", "Research Intern", "RA 모집", "교내 연구")),
    Rule("ict_linked_intern", 3, ("ICT 학점연계", "학점연계 프로젝트", "체험형 인턴", "추천채용", "공공 연구원 인턴")),
)

# 본인 진로 약감점 (후순위, 배제 X)
DEPRIORITIZE_RULES: tuple[Rule, ...] = (
    Rule("web_dev_overcrowded", -3, ("프론트엔드", "Frontend", "Front-end", "퍼블리셔", "퍼블리싱", "Vue.js 개발", "React 개발자")),
    Rule("data_eng_lowpri", -2, ("데이터 엔지니어", "Data Engineer", "데이터엔지니어", "ETL", "데이터 파이프라인")),
    Rule("data_sci_grad_req", -4, ("데이터 사이언티스트", "Data Scientist", "데이터과학자", "ML 리서치", "ML Research", "AI Researcher", "Research Scientist", "사이언티스트")),
)

# 사용자 의도(2026-05-22): 졸업 전 인턴 위주라 '전환형' 가산은 유보 — 키워드 약화
CONVERSION_REVISED: tuple[Rule, ...] = (
    Rule("long_term_burden", -2, ("장기현장실습", "6개월", "1년 인턴", "12개월 인턴")),
)

# 사용자 명시 배제: 점수 깊게 깎아서 D grade로 강제 → '제외' decision
EXCLUDE_RULES: tuple[Rule, ...] = (
    Rule("excl_disability", -12, ("장애인 특별전형", "장애인특별전형", "장애인 채용", "장애인 특별채용", "장애인 우선", "장애인전형", "장애인 인턴")),
    Rule("excl_designer", -10, ("Product Designer", "Visual Designer", "UX Designer", "UI Designer", "Graphic Designer", "디자이너", "VM Designer", "UX/UI", "그래픽", "디자인 직군", "디자인 인턴", "프로덕트 디자인", "디자인팀", "디자인 체험")),
    Rule("excl_md_vm_buyer", -8, ("MD ", "Merchandiser", "VM ", "Visual Merchandiser", "Inventory Planner", "BUYER", "Buyer", "바이어", "VMD")),
    Rule("excl_marketing_pr", -6, ("마케터", "Marketer", "Marketing Intern", "콘텐츠 마케터", "브랜드 마케터", "퍼포먼스 마케터", "광고 마케터", "콘텐츠 매니저", "Editor", "에디터", "기자", "Public Relations", "PR ", "홍보 담당")),
    Rule("excl_non_it_ops", -6, ("총무", "사무보조", "사회복지", "물류 ", "물류운영", "행정", "회계", "재무", "총괄 운영")),
    Rule("excl_game", -5, ("게임", " game ", "Game ", "GAME ")),
    Rule("excl_mall_retail", -8, ("매장 ", "Store Manager", "Sales Associate", "Sales Specialist", "Sales Manager", "세일즈", "Sales Intern", "영업 인턴", "영업직", "영업사원", "영업담당", "영업 담당", "영업 직무", "영업 신입")),
    Rule("excl_metaverse", -10, ("메타버스", "Metaverse", "NAVER Z", "naverz", "ZEPETO", "제페토", "VR 콘텐츠", "AR 콘텐츠", "Metaverse Platform", "메타버스 플랫폼", "Web3", "NFT", "블록체인 게임")),
    Rule("excl_civil_construction", -12, ("도시개발", "도시 개발", "도시인프라", "도시 인프라", "한국해외인프라도시개발", "KIND", "토목", "Civil Engineering", "건축 설계", "도로건설", "도로 건설", "건설사", "건설현장", "시공", "Construction", "Urban Development", "철도공단", "고속도로", "건축사", "현장소장")),
)

# 본인 진로 라드맵에 직접 명시된 회사 — 강가산
WHITELIST_COMPANY_RULES: tuple[Rule, ...] = (
    Rule("priority_company", 3, (
        "안랩", "AhnLab",
        "삼성SDS", "Samsung SDS",
        "NHN Cloud", "NHN클라우드",
        "가비아", "Gabia",
        "한국수출입은행", "수출입은행",
        "한국예탁결제원", "KSD", "예탁결제원",
        "한국거래소", "KRX",
        "코스콤", "KOSCOM",
        "NICE평가정보", "NICE평가",
        "한컴", "한글과컴퓨터",
        "티맥스", "TmaxSoft",
        "더존비즈온",
        "이스트소프트", "ESTsoft",
        "파수", "Fasoo",
        "KB라이프", "KB금융",
        "신한DS", "신한카드",
        "현대오토에버", "현대 오토에버",
    )),
)


@dataclass(frozen=True)
class Notice:
    message_id: str
    thread_id: str
    sender: str
    subject: str
    snippet: str
    date: str
    to: str

    @property
    def search_text(self) -> str:
        return f"{self.subject}\n{self.snippet}"


@dataclass(frozen=True)
class ScoredNotice:
    notice: Notice
    label_key: str
    score: int
    grade: str
    decision: str
    positives: tuple[str, ...]
    negatives: tuple[str, ...]
    date_iso: str
    deadline: str


def authenticate() -> Credentials:
    creds: Credentials | None = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), list(SCOPES))
    if creds and creds.valid:
        return creds
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        _ = TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
        return creds
    if not CREDENTIALS_PATH.exists():
        raise FileNotFoundError(
            f"credentials.json 이 없음. GCP 콘솔에서 OAuth Desktop 클라이언트 받아 {CREDENTIALS_PATH} 위치에 두기."
        )
    flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_PATH), list(SCOPES))
    creds = cast(Credentials, flow.run_local_server(port=0))
    _ = TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
    return creds


def resolve_label_id(service: Any, label_name: str) -> str:
    response = service.users().labels().list(userId="me").execute()
    labels = cast(list[dict[str, Any]], response.get("labels", []))
    for label in labels:
        if label.get("name") == label_name:
            return cast(str, label["id"])
    raise KeyError(f"label not found: {label_name}")


def list_messages(service: Any, label_id: str, newer_than_days: int | None, max_results: int, extra_query: str = "") -> list[dict[str, str]]:
    parts: list[str] = []
    if newer_than_days:
        parts.append(f"newer_than:{newer_than_days}d")
    if extra_query.strip():
        parts.append(extra_query.strip())
    query = " ".join(parts)
    out: list[dict[str, str]] = []
    page_token: str | None = None
    while True:
        request = service.users().messages().list(
            userId="me",
            labelIds=[label_id],
            q=query,
            maxResults=min(100, max_results - len(out)),
            pageToken=page_token,
        )
        response = cast(dict[str, Any], request.execute())
        for message in cast(list[dict[str, str]], response.get("messages", [])):
            out.append({"id": message["id"], "threadId": message["threadId"]})
            if len(out) >= max_results:
                return out
        page_token = cast(str | None, response.get("nextPageToken"))
        if not page_token:
            return out


def fetch_notice(service: Any, message_id: str, thread_id: str) -> Notice:
    response = cast(
        dict[str, Any],
        service.users().messages().get(userId="me", id=message_id, format="metadata", metadataHeaders=["Subject", "From", "Date", "To"]).execute(),
    )
    headers = {h["name"]: h["value"] for h in cast(list[dict[str, str]], response.get("payload", {}).get("headers", []))}
    return Notice(
        message_id=message_id,
        thread_id=thread_id,
        sender=headers.get("From", ""),
        subject=headers.get("Subject", ""),
        snippet=cast(str, response.get("snippet", "")),
        date=headers.get("Date", ""),
        to=headers.get("To", ""),
    )


DEADLINE_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"~\s*(\d{1,2})\s*[./]\s*(\d{1,2})"),
    re.compile(r"~\s*(\d{1,2})\s*월\s*(\d{1,2})\s*일?"),
    re.compile(r"(\d{1,2})/(\d{1,2})\s*\([월화수목금토일]\)?\s*마감"),
    re.compile(r"마감[\s:]*(\d{1,2})\s*[./월]\s*(\d{1,2})"),
    re.compile(r"deadline[\s:]+(\d{1,2})[./](\d{1,2})", re.IGNORECASE),
    re.compile(r"(\d{1,2})\s*월\s*(\d{1,2})\s*일\s*까지"),
)

DATE_RFC_RE = re.compile(r"(\d{1,2})\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(\d{4})")
_MONTH_MAP = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}


def parse_date_iso(rfc_date: str) -> str:
    match = DATE_RFC_RE.search(rfc_date)
    if not match:
        return ""
    day = int(match.group(1))
    month = _MONTH_MAP.get(match.group(2), 0)
    year = int(match.group(3))
    return f"{year:04d}-{month:02d}-{day:02d}"


def freshness_penalty(date_iso: str, today: dt.date) -> tuple[int, str]:
    if not date_iso:
        return 0, ""
    try:
        d = dt.date.fromisoformat(date_iso)
    except ValueError:
        return 0, ""
    days = (today - d).days
    if days < 0 or days <= 30:
        return 0, ""
    if days <= 90:
        return -1, "stale_3m"
    if days <= 180:
        return -2, "stale_6m"
    if days <= 365:
        return -4, "stale_1y"
    return -6, "stale_old"


def extract_text_from_payload(part: dict[str, Any], target_mime: str) -> str:
    mime = cast(str, part.get("mimeType", ""))
    if mime == target_mime:
        data = cast(str, part.get("body", {}).get("data", ""))
        if data:
            padded = data + "=" * (-len(data) % 4)
            try:
                return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")
            except (ValueError, UnicodeDecodeError):
                return ""
    for sub in cast(list[dict[str, Any]], part.get("parts", [])):
        text = extract_text_from_payload(sub, target_mime)
        if text:
            return text
    return ""


def fetch_body_text(service: Any, message_id: str) -> str:
    response = cast(
        dict[str, Any],
        service.users().messages().get(userId="me", id=message_id, format="full").execute(),
    )
    payload = cast(dict[str, Any], response.get("payload", {}))
    text = extract_text_from_payload(payload, "text/plain")
    if not text:
        html = extract_text_from_payload(payload, "text/html")
        text = re.sub(r"<[^>]+>", " ", html) if html else ""
    return text[:5000]


def extract_query_keywords(query: str) -> tuple[str, ...]:
    if not query.strip():
        return ()
    inside = query.strip()
    inside = re.sub(r"^\(\s*|\s*\)$", "", inside)
    parts = re.split(r"\s+OR\s+", inside, flags=re.IGNORECASE)
    out: list[str] = []
    for part in parts:
        kw = part.strip().strip('"').strip("'")
        if kw:
            out.append(kw)
    return tuple(out)


def match_query_keywords(text: str, keywords: tuple[str, ...]) -> tuple[str, ...]:
    if not keywords:
        return ()
    lowered = text.lower()
    matched: list[str] = []
    for kw in keywords:
        kw_lower = kw.lower()
        if kw_lower in lowered:
            matched.append(kw)
    return tuple(matched)


GRADE_REQ_RE = re.compile(r"(\d학년(?:\s*[~-]\s*\d학년)?|졸업예정자|기졸업자|재학생|취업준비생|졸업유예자)")
MAJOR_REQ_RE = re.compile(r"(컴퓨터공학|컴공|소프트웨어학|소프트웨어공학|SW전공|전산학|전자공학|전기공학|산업공학|통계학|수학과|경영학|회계학|전공\s*무관|이공계|문과|이과)")
DURATION_RE = re.compile(r"(\d+\s*개월|\d+\s*주\s*간?|\d+\s*년|단기|장기|상시)")
LOCATION_RE = re.compile(r"(서울\s*[가-힣]+구|판교|성남|강남|광교|역삼|을지로|여의도|광화문|구로|마포|용산|분당|수원|평택|화성|기흥|이천|청라|송도|일산|부산|대구|대전|광주|울산|세종|제주|원격|재택|하이브리드)")
SALARY_RE = re.compile(r"(월급?\s*\d{2,4}\s*만\s*원|시급\s*\d{4,7}\s*원|연봉\s*\d{3,5}\s*만\s*원|월\s*\d{2,4}만)")
APPLY_URL_RE = re.compile(r"(https?://[^\s\"'<>]+(?:apply|recruit|jobs?|career|hr|채용)[^\s\"'<>]*)", re.IGNORECASE)


def summarize_body(text: str) -> dict[str, list[str] | str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    return {
        "grades": sorted({m for m in GRADE_REQ_RE.findall(cleaned)})[:3],
        "majors": sorted({m for m in MAJOR_REQ_RE.findall(cleaned)})[:5],
        "durations": sorted({m for m in DURATION_RE.findall(cleaned)})[:3],
        "locations": sorted({m for m in LOCATION_RE.findall(cleaned)})[:3],
        "salaries": sorted({m for m in SALARY_RE.findall(cleaned)})[:2],
        "apply_url": (APPLY_URL_RE.search(cleaned).group(1) if APPLY_URL_RE.search(cleaned) else ""),
        "excerpt": cleaned[:450],
    }


def render_detail_card(idx: int, result: "ScoredNotice", summary: dict[str, list[str] | str], matched_query_kw: tuple[str, ...] = ()) -> list[str]:
    subject = result.notice.subject.replace("|", "\\|")
    sender = result.notice.sender.replace("|", "\\|")
    pos = ", ".join(result.positives) or "—"
    neg = ", ".join(result.negatives) or "—"
    grades = ", ".join(cast(list[str], summary.get("grades", []))) or "—"
    majors = ", ".join(cast(list[str], summary.get("majors", []))) or "—"
    durations = ", ".join(cast(list[str], summary.get("durations", []))) or "—"
    locations = ", ".join(cast(list[str], summary.get("locations", []))) or "—"
    salaries = ", ".join(cast(list[str], summary.get("salaries", []))) or "—"
    apply_url = cast(str, summary.get("apply_url", "") or "—")
    excerpt = cast(str, summary.get("excerpt", ""))
    matched_str = ", ".join(matched_query_kw) if matched_query_kw else "—"
    return [
        f"### {idx}. {subject}",
        "",
        f"- **점수 / 결정**: {result.score} ({result.grade}) — {result.decision}",
        f"- **수신일 / 마감**: {result.date_iso} / **{result.deadline or '미추출'}**",
        f"- **발신**: {sender}",
        f"- **쿼리 매칭 키워드**: {matched_str}",
        f"- **점수 근거 (가산)**: {pos}",
        f"- **점수 근거 (감점)**: {neg}",
        f"- **학년 / 전공**: {grades} / {majors}",
        f"- **기간 / 장소 / 급여**: {durations} / {locations} / {salaries}",
        f"- **지원 URL**: {apply_url}",
        f"- **요약**: {excerpt}",
        "",
    ]


def extract_deadline(text: str) -> str:
    for pattern in DEADLINE_PATTERNS:
        match = pattern.search(text)
        if match:
            try:
                month = int(match.group(1))
                day = int(match.group(2))
                if 1 <= month <= 12 and 1 <= day <= 31:
                    return f"{month}/{day}"
            except (ValueError, IndexError):
                continue
    return ""


def score_for_label(notice: Notice, label_key: str, query_keywords: tuple[str, ...] = (), oneshot_mode: bool = False) -> ScoredNotice:
    score = 0
    positives: list[str] = []
    negatives: list[str] = []
    text = notice.search_text

    if oneshot_mode:
        rule_pos: tuple[Rule, ...] = POSITIVE_RULES + PRIORITY_BOOST_RULES
    else:
        rule_pos = POSITIVE_RULES + PRIORITY_BOOST_RULES + WHITELIST_COMPANY_RULES
    if label_key == "promo":
        rule_pos = rule_pos + PROMO_BONUS_RULES
    for rule in rule_pos:
        matches = find_matches(text, rule)
        if matches:
            score += rule.score
            positives.append(f"{rule.name}:{'/'.join(matches)}")
    # NEGATIVE_RULES에서 conversion_burden 빼고 약화된 룰로 대체
    negative_set = tuple(r for r in NEGATIVE_RULES if r.name != "conversion_burden") + CONVERSION_REVISED + DEPRIORITIZE_RULES + EXCLUDE_RULES
    for rule in negative_set:
        matches = find_matches(text, rule)
        if matches:
            score += rule.score
            negatives.append(f"{rule.name}:{'/'.join(matches)}")

    if oneshot_mode and query_keywords:
        subject_matches = match_query_keywords(notice.subject, query_keywords)
        if subject_matches:
            score += 3 * len(subject_matches)
            positives.append(f"query_subject(+{3*len(subject_matches)}):{'/'.join(subject_matches)}")
        snippet_matches = match_query_keywords(notice.snippet, query_keywords)
        snippet_only = tuple(m for m in snippet_matches if m not in subject_matches)
        if snippet_only:
            score += 1 * len(snippet_only)
            positives.append(f"query_snippet(+{len(snippet_only)}):{'/'.join(snippet_only)}")
    date_iso = parse_date_iso(notice.date)
    fresh_pen, fresh_tag = freshness_penalty(date_iso, dt.date.today())
    if fresh_pen:
        score += fresh_pen
        negatives.append(f"freshness:{fresh_tag}({fresh_pen})")
    return ScoredNotice(
        notice=notice,
        label_key=label_key,
        score=score,
        grade=grade_from_score(score),
        decision=decision_from_score(score),
        positives=tuple(positives),
        negatives=tuple(negatives),
        date_iso=date_iso,
        deadline=extract_deadline(notice.subject + " " + notice.snippet),
    )


COMPANY_BRACKET_RE = re.compile(r"\[([^\]]{1,30})\]")


def extract_company(subject: str) -> str:
    matches = COMPANY_BRACKET_RE.findall(subject)
    for token in matches:
        token_stripped = token.strip()
        if not token_stripped:
            continue
        if any(skip in token_stripped for skip in ("채용공고", "공고 게재", "공고게재", "리마인드", "공고 등록", "홍보 요청", "재송부", "Fwd", "확인 후", "마감", "필수")):
            continue
        return token_stripped
    return "(괄호 없음)"


def extract_sender_domain(sender: str) -> str:
    match = re.search(r"<([^>]+)>", sender)
    email = match.group(1) if match else sender
    if "@" in email:
        return email.split("@", 1)[1].strip()
    return email.strip()


def render_patterns(results: list[ScoredNotice], label_key: str, top_n: int) -> list[str]:
    subset = [r for r in results if r.label_key == label_key]
    if not subset:
        return [f"_{label_key} 데이터 없음_", ""]
    companies = Counter(extract_company(r.notice.subject) for r in subset)
    domains = Counter(extract_sender_domain(r.notice.sender) for r in subset)
    positives_flat = Counter(
        sig.split(":", 1)[0]
        for r in subset
        for sig in r.positives
    )
    negatives_flat = Counter(
        sig.split(":", 1)[0]
        for r in subset
        for sig in r.negatives
    )
    out: list[str] = []
    out += [f"### 회사/태그 출현 빈도 Top {top_n}", ""]
    out += ["| 회사/태그 | 건수 |", "|---|---:|"]
    for name, count in companies.most_common(top_n):
        out.append(f"| {name.replace('|', '\\|')} | {count} |")
    out += ["", f"### 발신 도메인 Top {top_n}", ""]
    out += ["| 도메인 | 건수 |", "|---|---:|"]
    for name, count in domains.most_common(top_n):
        out.append(f"| {name.replace('|', '\\|')} | {count} |")
    out += ["", "### Positive 시그널 빈도", ""]
    out += ["| 룰 | 건수 |", "|---|---:|"]
    for name, count in positives_flat.most_common():
        out.append(f"| {name} | {count} |")
    out += ["", "### Negative/Exclude 시그널 빈도", ""]
    out += ["| 룰 | 건수 |", "|---|---:|"]
    for name, count in negatives_flat.most_common():
        out.append(f"| {name} | {count} |")
    out += [""]
    return out


def render_report(results: list[ScoredNotice], window_days: int | None, top_n: int, patterns: bool) -> str:
    today = dt.date.today().isoformat()
    by_label: dict[str, list[ScoredNotice]] = {"intern": [], "recommend": [], "regular": [], "promo": []}
    for result in results:
        if result.label_key in by_label:
            by_label[result.label_key].append(result)

    window_label = f"최근 {window_days}일" if window_days else "전체 라벨 (윈도우 없음)"
    counts_str = f"인턴 {len(by_label['intern'])} / 추천채용 {len(by_label['recommend'])}"
    if by_label["regular"]:
        counts_str += f" / 정규직 {len(by_label['regular'])}"
    if by_label["promo"]:
        counts_str += f" / 홍보 {len(by_label['promo'])}"
    out = [
        f"# Gmail 인턴/추천채용/홍보 리포트 — {today}",
        "",
        f"- 윈도우: {window_label}",
        f"- 총 수집: {counts_str}",
        "- 결정 기준: 점수 ≥10 바로확인 / ≥6 공개URL검색 / ≥3 보류 / 그외 제외",
        "- 강가산: cloud/infra/devops, 금융IT, 보안, QA자동화, 화이트리스트 회사",
        "- 약감점(후순위): 웹개발, 데이터엔지니어, 데이터사이언티스트(대학원)",
        "- 배제: 장애인전형, 디자이너, MD/VM/바이어, 마케팅/PR, 게임, 메타버스, 영업",
        "",
    ]

    label_titles = {
        "intern": "## [공고] 인턴·계약(전환형) Top",
        "recommend": "## [추천채용] Top",
        "regular": "## [공고] 정규직 Top (졸업 후 추적용)",
        "promo": "## [홍보] 취업교육·행사 Top",
    }
    iter_keys = [k for k in ("intern", "recommend", "regular", "promo") if by_label[k]]
    for key in iter_keys:
        rows = sorted(by_label[key], key=lambda r: r.score, reverse=True)[:top_n]
        out += [label_titles[key], ""]
        if not rows:
            out += ["_없음_", ""]
            continue
        out += [
            "| # | 수신일 | 마감 | Subject | 내용 발췌 | 시그널 | G/S |",
            "|---:|---|---|---|---|---|---|",
        ]
        for idx, result in enumerate(rows, 1):
            subject = result.notice.subject.replace("|", "\\|").replace("\n", " ")[:75]
            snippet_clean = re.sub(r"\s+", " ", result.notice.snippet).replace("|", "\\|")[:110]
            pos_short = ", ".join(p.split(":", 1)[0] for p in result.positives)
            neg_short = ", ".join(n.split(":", 1)[0] for n in result.negatives)
            sig_compact = pos_short
            if neg_short:
                sig_compact += f" / −{neg_short}"
            out.append(
                f"| {idx} | {result.date_iso} | {result.deadline} | {subject} | {snippet_clean} | {sig_compact} | {result.grade}/{result.score} |"
            )
        out += [""]
    if patterns:
        out += ["---", ""]
        pattern_titles = {
            "intern": "## 패턴 분석 — [공고] 인턴·계약(전환형)",
            "recommend": "## 패턴 분석 — [추천채용]",
            "regular": "## 패턴 분석 — [공고] 정규직",
            "promo": "## 패턴 분석 — [홍보] 취업교육·행사",
        }
        for key in iter_keys:
            out += [pattern_titles[key], ""]
            out += render_patterns(results, key, top_n)
    return "\n".join(out) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Gmail API 일일 인턴/홍보 리포트")
    _ = parser.add_argument("--intern-label", default="4. 학생/[공고] 인턴·계약(전환형)")
    _ = parser.add_argument("--promo-label", default="4. 학생/[홍보] 취업교육·행사")
    _ = parser.add_argument("--recommend-label", default="3. 조교 선생님/추천채용")
    _ = parser.add_argument("--days", type=int, default=3, help="최근 N일 (--all과 배타)")
    _ = parser.add_argument("--all", action="store_true", help="전체 라벨 sweep (윈도우 없음)")
    _ = parser.add_argument("--max-per-label", type=int, default=500, help="라벨별 fetch 상한 (--all일 땐 자동 5000)")
    _ = parser.add_argument("--top", type=int, default=20, help="라벨별 상위 N개만 리포트")
    _ = parser.add_argument("--no-patterns", action="store_true", help="패턴 분석 섹션 끄기")
    _ = parser.add_argument("--deep", type=int, default=0, help="라벨별 Top N건은 본문 fetch해서 마감일 재추출 (0=끔)")
    _ = parser.add_argument("--query", type=str, default="", help="Gmail q에 추가할 키워드 식 (예: '(robot OR firmware OR RTOS)')")
    _ = parser.add_argument("--query-name", type=str, default="", help="--query 사용 시 출력 파일 이름 슬러그 (예: 'robot_system_c_driver')")
    _ = parser.add_argument("--regular-label", default="4. 학생/[공고] 정규직")
    _ = parser.add_argument("--include-regular", action="store_true", help="정규직 라벨도 sweep (졸업 후 추적용)")
    _ = parser.add_argument("--llm", type=int, default=0, help="라벨별 Top N건 Claude Haiku로 분류 (0=끔). --deep 와 함께 권장")
    args = parser.parse_args()

    creds = authenticate()
    service = build("gmail", "v1", credentials=creds, cache_discovery=False)

    is_all = cast(bool, args.all)
    days: int | None = None if is_all else cast(int, args.days)
    max_per_label = 5000 if is_all else cast(int, args.max_per_label)
    extra_query = cast(str, args.query)
    query_keywords = extract_query_keywords(extra_query)
    include_regular = cast(bool, args.include_regular) or bool(extra_query)

    targets = [
        ("intern", cast(str, args.intern_label)),
        ("recommend", cast(str, args.recommend_label)),
    ]
    if include_regular:
        targets.append(("regular", cast(str, args.regular_label)))
    if not extra_query:
        targets.append(("promo", cast(str, args.promo_label)))
    results: list[ScoredNotice] = []
    for label_key, label_name in targets:
        label_id = resolve_label_id(service, label_name)
        refs = list_messages(service, label_id, days, max_per_label, extra_query)
        print(f"[{label_key}] listing -> {len(refs)} refs; fetching metadata...", flush=True)
        for idx, ref in enumerate(refs, 1):
            notice = fetch_notice(service, ref["id"], ref["threadId"])
            results.append(score_for_label(notice, label_key, query_keywords, oneshot_mode=bool(extra_query)))
            if idx % 200 == 0:
                print(f"  [{label_key}] {idx}/{len(refs)}", flush=True)

    deep_n = cast(int, args.deep)
    body_summaries: dict[str, dict[str, list[str] | str]] = {}
    body_texts: dict[str, str] = {}
    if deep_n > 0:
        results.sort(key=lambda r: r.score, reverse=True)
        by_label: dict[str, list[int]] = {}
        for idx, r in enumerate(results):
            by_label.setdefault(r.label_key, []).append(idx)
        targets_to_deepen: list[int] = []
        for label_key, idx_list in by_label.items():
            targets_to_deepen.extend(idx_list[:deep_n])
        print(f"[deep] body-fetching {len(targets_to_deepen)} top messages...", flush=True)
        for n, target_idx in enumerate(targets_to_deepen, 1):
            r = results[target_idx]
            try:
                body = fetch_body_text(service, r.notice.message_id)
            except Exception as exc:
                print(f"  [deep] fetch failed for {r.notice.message_id}: {exc}", flush=True)
                continue
            combined = r.notice.subject + " " + r.notice.snippet + " " + body
            new_deadline = extract_deadline(combined)
            if new_deadline and new_deadline != r.deadline:
                results[target_idx] = replace(r, deadline=new_deadline)
            body_summaries[r.notice.message_id] = summarize_body(body or r.notice.snippet)
            body_texts[r.notice.message_id] = combined
            if n % 25 == 0:
                print(f"  [deep] {n}/{len(targets_to_deepen)}", flush=True)

    llm_n = cast(int, args.llm)
    llm_results: dict[str, Any] = {}
    if llm_n > 0:
        from llm_classify import classify_batch
        results.sort(key=lambda r: r.score, reverse=True)
        by_label_llm: dict[str, list[int]] = {}
        for idx, r in enumerate(results):
            by_label_llm.setdefault(r.label_key, []).append(idx)
        llm_targets: list[int] = []
        for label_key, idx_list in by_label_llm.items():
            llm_targets.extend(idx_list[:llm_n])
        batch_items: list[tuple[str, str, str, str]] = []
        for target_idx in llm_targets:
            r = results[target_idx]
            body = body_texts.get(r.notice.message_id, "")
            batch_items.append((r.notice.message_id, r.notice.subject, r.notice.snippet, body))
        print(f"[llm] classifying {len(batch_items)} messages via Claude Haiku (parallel=5)...", flush=True)
        llm_results = classify_batch(
            batch_items,
            max_workers=5,
            progress_callback=lambda d, t: print(f"  [llm] {d}/{t}", flush=True),
        )
        ok = sum(1 for v in llm_results.values() if not v.raw_error)
        print(f"[llm] done: {ok}/{len(batch_items)} classified ok", flush=True)

    REPORTS_DIR.mkdir(exist_ok=True)
    query_name = cast(str, args.query_name).strip()
    if extra_query and query_name:
        suffix = f"_oneshot_{query_name}"
    elif is_all:
        suffix = "_all"
    else:
        suffix = f"_d{days}"
    report_path = REPORTS_DIR / f"{dt.date.today().isoformat()}{suffix}.md"
    markdown = render_report(results, days, cast(int, args.top), patterns=not cast(bool, args.no_patterns))
    if extra_query:
        markdown = markdown.replace(
            "- 결정 기준:",
            f"- 쿼리: `{extra_query}`\n- 쿼리 키워드 수: {len(query_keywords)}\n- 결정 기준:",
            1,
        )
    if llm_results:
        # === 이번 주 추천 Top 5 (진로 기조 매칭 + D-7 또는 fit 7+) ===
        from datetime import date as _date, timedelta as _td
        today_d = _date.today()
        d7_d = today_d + _td(days=7)
        rec_lines: list[str] = []
        candidates: list[tuple[ScoredNotice, Any]] = []
        for r in results:
            c = llm_results.get(r.notice.message_id)
            if c is None or c.raw_error:
                continue
            if c.fit_score < 7:
                continue
            candidates.append((r, c))
        # 우선순위: (1) D-7 이내 마감 + fit 7+ → (2) 마감 만료 안 한 fit 8+ → (3) 나머지 fit 점수
        def rec_key(t: tuple[ScoredNotice, Any]) -> tuple[int, int]:
            r, c = t
            deadline_score = 0
            try:
                if c.deadline and c.deadline != "null":
                    dl = _date.fromisoformat(c.deadline)
                    if today_d <= dl <= d7_d:
                        deadline_score = 100
                    elif dl >= today_d:
                        deadline_score = 50
                    else:
                        deadline_score = 0
            except (ValueError, TypeError):
                pass
            return (deadline_score + c.fit_score, c.fit_score)
        candidates.sort(key=rec_key, reverse=True)
        top5 = candidates[:5]
        rec_lines = ["", "---", "", "## 🎯 이번 주 추천 Top 5 — 진로 기조 + 마감 임박 통합", ""]
        if top5:
            rec_lines += ["| # | 마감/액션 | 회사 | 직무 | fit | 추천 근거 |", "|---:|---|---|---|---:|---|"]
            for n, (r, c) in enumerate(top5, 1):
                action = "[D-?]"
                try:
                    if c.deadline and c.deadline != "null":
                        dl = _date.fromisoformat(c.deadline)
                        d_diff = (dl - today_d).days
                        if d_diff < 0:
                            action = f"만료(다음 사이클)"
                        elif d_diff == 0:
                            action = "**오늘 마감 ⚠️**"
                        elif d_diff <= 7:
                            action = f"**D-{d_diff} ⏰**"
                        else:
                            action = f"D-{d_diff}"
                    else:
                        action = "—"
                except (ValueError, TypeError):
                    action = "—"
                subj = r.notice.subject.replace("|", "\\|")[:60]
                rec_lines.append(f"| {n} | {action} | {c.company_type} | {c.role_specific.replace('|', '\\|')[:40] or c.role_track} | {c.fit_score} | {c.fit_reason.replace('|', '\\|')[:80]} |")
            rec_lines += ["", "**Subject 풀버전 + 본문 발췌는 아래 '상세 카드' 섹션 참조.**", ""]
        else:
            rec_lines += ["_fit 7+ 후보 없음. 룰 점검 또는 다음 sweep 대기._", ""]
        markdown += "\n".join(rec_lines)

        llm_lines = ["", "---", "", "## 🤖 LLM 재분류 Top — Claude Haiku 기반 직무·자격 추출", "", "fit_score 기준 정렬. 본인 진로 5축(DevOps/Cloud/금융IT/PM/QA/보안) + 자력 갭 + 학년 자격까지 평가.", "", "| # | 회사 유형 | role | 직무 | 학년 | fit | 마감 | 요약 | 근거 |", "|---:|---|---|---|---|---:|---|---|---|"]
        llm_sortable = [(results[i], llm_results.get(results[i].notice.message_id)) for i in range(len(results))]
        llm_sortable = [(r, c) for r, c in llm_sortable if c is not None and not c.raw_error]
        llm_sortable.sort(key=lambda t: (t[1].fit_score, t[0].score), reverse=True)
        for n, (r, c) in enumerate(llm_sortable[:50], 1):
            year_str = ", ".join(c.year_eligible) or "—"
            summary_clean = c.summary.replace("|", "\\|")[:80]
            reason_clean = c.fit_reason.replace("|", "\\|")[:60]
            role_str = f"{c.role_track} ({c.role_specific.replace('|', '\\|')[:30]})" if c.role_specific else c.role_track
            llm_lines.append(
                f"| {n} | {c.company_type} | {role_str} | {r.notice.subject.replace('|', '\\|')[:50]} | {year_str} | {c.fit_score} | {c.deadline or '—'} | {summary_clean} | {reason_clean} |"
            )
        markdown += "\n".join(llm_lines) + "\n"

    if body_summaries:
        results_sorted = sorted(results, key=lambda r: r.score, reverse=True)
        detail_lines = ["", "---", "", "## 상세 카드 — 본문 fetch한 Top 회사들", ""]
        seen_per_label: dict[str, int] = {}
        for r in results_sorted:
            if r.notice.message_id not in body_summaries:
                continue
            count = seen_per_label.get(r.label_key, 0)
            if count >= 15:
                continue
            seen_per_label[r.label_key] = count + 1
            label_title = {"intern": "[인턴]", "recommend": "[추천채용]", "regular": "[정규직]", "promo": "[홍보]"}.get(r.label_key, r.label_key)
            text_for_match = body_texts.get(r.notice.message_id, "") or (r.notice.subject + " " + r.notice.snippet)
            matched_kw = match_query_keywords(text_for_match, query_keywords)
            card = render_detail_card(count + 1, r, body_summaries[r.notice.message_id], matched_kw)
            card[2] = f"- **라벨**: {label_title} · " + card[2].lstrip("- ")
            detail_lines.extend(card)
        markdown += "\n".join(detail_lines)
    _ = report_path.write_text(markdown, encoding="utf-8")
    print(f"report: {report_path}")
    print(json.dumps({"total": len(results), "intern": sum(1 for r in results if r.label_key == 'intern'), "promo": sum(1 for r in results if r.label_key == 'promo')}, ensure_ascii=False))


if __name__ == "__main__":
    main()
