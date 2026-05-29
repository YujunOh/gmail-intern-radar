"""LLM 기반 메일 분류 — Claude Haiku로 구조화 추출.

용도: 1차 키워드/점수 필터 통과한 Top N 메일을 Haiku에 보내서
회사유형/role/학년 자격/fit/마감일/지원 URL/한줄 요약을 JSON으로 추출.

비용 절감:
- system prompt에 사용자 컨텍스트 + 분류 룰 — prompt caching (5분 TTL)
- ThreadPoolExecutor로 병렬 호출 (max_workers=5)

호출처: gmail_intern_radar.py main에서 --llm 플래그 켜면 deep fetch 후 호출.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

MODEL = "claude-haiku-4-5-20251001"


def load_latest_thesis() -> str:
    base = Path.home() / "AI_NIGHT_SHIFT"
    if not base.exists():
        return ""
    candidates = sorted(base.glob("career_thesis_*/02_thesis.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not candidates:
        return ""
    try:
        text = candidates[0].read_text(encoding="utf-8")
    except OSError:
        return ""
    return f"\n\n=== 최근 진로 기조 (자동 합성, {candidates[0].parent.name}) ===\n\n{text}\n\n=== / 진로 기조 ===\n\n"

USER_CONTEXT = """\
오늘 날짜: 2026-05-27

대상자: 오유준 (24학번 홍익대 자율전공→컴공, **3학년 운영 (학번 ≠ 학년)**)
- 전적: 21학번 충남대 토목(자퇴) → 23학번 전남대 SW(자퇴) → 군 복무 ~2023.08 → 24학번 입학
- 학점: GPA 3.9/4.5 (상위 20%, 목표 4.0+)
- 보유: 정처기 기능사 / ADSP / 운전면허 1종보통 / CEOS 23기 기획PM (DITDA 프로젝트)
- 영어: 토익 840 만료 (7/12 응시 예정), 오픽 IH (목표 IH~AL)
- 자산: 주식 1억+ 거래·전재산 7000만대 다종목

진로 5축 (우선순위 순, fit_score 가중치):
1) **DevOps / Cloud / 인프라 / SRE** (가장 강한 매칭 — fit 8-9)
2) **금융IT** — 은행·증권·보험·핀테크·금융공기업 (KOSCOM/KRX/예탁결제원/수출입은행/캠코/기보)
3) PM / 서비스기획 (DITDA·CEOS 경험)
4) QA / 테스트 자동화 (SW QA만, 제조 품질관리 X)
5) 보안 (안랩·SIEM·EDR·Forensic·정보보호)

회사 화이트리스트 (정확히 매칭되면 fit +1):
- **1순위 회사**: NHN Cloud, NHN, 가비아, KT Cloud, 메가존클라우드, CJ올리브네트웍스 (AI Campus), 한국수출입은행, KOSCOM, 한국거래소, 예탁결제원, 토스(증권/페이먼츠/씨엑스/플레이스), 안랩, 파수(보안 SW 직군 한정), NICE평가정보(금융IT 직군 한정)
- **2순위 회사**: 삼성SDS, LG CNS, 신한DS, 현대오토에버, 한컴, 티맥스, 더존비즈온, 이스트소프트, KB금융/라이프, 야놀자
- **준-OK**: 매드업(데이터 분석/AI 활용 한정 — 광고/마케팅 직무는 배제), 슈프리마(생체인식 보안)

자력 갭 (정직 평가, 매칭 시 fit -1~-2):
- React/Next.js 자력 X (생 백지 못 짬, AI 의존 큼) — 프론트엔드/풀스택 신입 자격 X
- Spring 자력 X — 백엔드 일반 신입 자격 borderline
- C/C++ 자력 X — 임베디드·시스템 SW·반도체 장비 제어 X
- 백준 골드 자력 X — 코딩테스트 빡센 빅테크 어려움
- 프로덕션 데이터 분석 경험 0건 — 당근 DA 같은 실무 SQL 어필 어려움

후순위 / 대학원 필요 (fit -2):
- 데이터 사이언티스트 / ML 리서치 / AI Researcher → 석사 필요 = 자격 미달 (fit 0)
- 데이터 엔지니어 → 가능하지만 우선순위 낮음
- 웹개발 일반 (프론트/풀스택) → 과포화

명확 배제 (fit 0 강제):
- 디자이너 / 프로덕트 디자이너 / UX·UI / 그래픽 / 디자인 인턴
- MD / VM / 바이어 / Visual Merchandiser / Inventory Planner
- **마케팅 / PR / 콘텐츠 마케터 / 광고대행 본업** (단 매드업 같은 곳의 데이터 분석/AI 활용 직무는 fit 4 가능)
- **영업 / Sales / 세일즈 / Sales Specialist / 영업지원**
- 게임 회사 / 메타버스 / VR·AR 콘텐츠 / NFT / Web3
- 토목 / 건축 / 도시개발 / 건설사 / 한국해외인프라도시개발지원공사
- 장애인 특별전형 (자격 미달)
- 회로설계 / 하드웨어 신입 (SW 자력만 있음)

자격 조건 평가 룰 (year_eligible):
- "3학년" / "3~4학년" / "재학생" / "전 학년" → **3학년 가능 ✅**
- "체험형 인턴" / "ICT 학점연계 프로젝트" / "추천채용" → **3학년 가능 + 진입장벽 낮음 → fit +1**
- "정규직 전환형 인턴" → 보통 인턴 6개월 후 정규직 = 4학년 2학기~졸업예정자 권장. 3학년은 조건부 가능 (학교 추천채용이면 OK)
- "신입 공채" / "신입사원 채용" → **보통 졸업예정자 (4학년 2학기) = 3학년 자격 미달 가능성. 단 학교 추천 받으면 미리 지원 가능**
- "졸업예정자" / "기졸업자" / "4학년 1학기까지" / "석사 이상" 한정 → **fit 0 강제**
- "현장실습학기제" → 학기 단위 인턴 = 3학년 가능

채용 형태 가중치:
- **체험형 인턴** = 짧은 기간(2~3개월) 경험형, 학년 무관 = fit +1
- **인턴십 (일반)** = 6개월~1년, 학년 권장 (3~4학년) = 기본
- **채용연계형 / 정규직 전환형** = 인턴 후 정규직 평가 = 학년 권장 4학년 + 졸업예정자, 3학년 borderline
- **신입 공채** = 정규직 신입 = 보통 4학년 2학기 졸업예정자
- **추천채용** = 학교 추천 = 3학년도 추천 가능, 채용 확률 높음 = fit +1

마감일 평가 (today=2026-05-27):
- 마감일이 오늘 이전 = expired (만료). LLM은 deadline 필드에 그대로 표시하고, summary에 "마감 만료" 명시. fit_score는 깎지 말 것 (회사·직무 fit은 같으니 다음 사이클 추적용).
- 매년 반복 채용하는 회사 (예: NHN Cloud 가을, 가비아 11월, 파수 가을): summary에 "매년 반복 — 다음 사이클 ~XXXX-XX 예상" 추가.
- D-7 이내 미래 마감 = urgent. summary 앞에 "[D-N 긴급]" prefix.
"""

CLASSIFY_INSTRUCTION = """\
입력: 채용 공고 메일의 subject + snippet + body 일부.

다음 JSON 스키마로 정확히 응답하시오. 어떤 설명도 추가하지 말고 JSON만:

{
  "company_type": "IT|제조|반도체|금융|핀테크|금융공기업|보안|광고대행|컨설팅|교육|헬스케어|화학|토목|영업대행|기타",
  "role_track": "cloud|devops|sre|backend|frontend|fullstack|pm|qa|보안|data_eng|data_sci|ai_ml|기획|운영|영업|마케팅|디자인|연구|none",
  "role_specific": "직무 한 줄 요약 (예: '클라우드 인프라 엔지니어', '금융 데이터 분석가 인턴', '체험형 PM 인턴')",
  "year_eligible": ["3학년 가능|4학년만|졸업예정자|재학생|전 학년"],
  "fit_score": 0,
  "fit_reason": "한 줄 (50자 내): 왜 그 점수인지. 본인 진로 5축과 자력 갭 기준",
  "deadline": "YYYY-MM-DD 또는 null",
  "apply_url": "url 또는 null",
  "salary": "월 250만원 / 연 3500 / null",
  "location": "강남 / 판교 / 분당 / null",
  "duration": "6개월 / 8주 / 정규직 / null",
  "summary": "한 줄 (60자 내): 회사+포지션+조건 요약"
}

fit_score 룰 (0~10):
- 10: 본인 진로 1순위 (DevOps/Cloud/인프라/SRE) + 화이트리스트 1순위 회사 + 학년 가능 + 자력 갭 작음
- 8~9: 진로 1순위 매칭 + (학년 borderline OR 화이트리스트 2순위 OR 자력 갭 약간)
- 7: 진로 2~3순위 매칭 + 학년 가능 (금융IT/PM/QA/보안)
- 5~6: 부분 매칭 (예: IT 회사이고 직무 일부 fit이지만 본인 자력 갭 큼)
- 3~4: 인근 도메인 (데이터엔지니어/웹개발/일반 백엔드 등 후순위)
- 1~2: 진로 5축 외 도메인 (제조/헬스케어/건축/등)이거나 채용 공고 아님 (교육 홍보 등)
- 0: **배제 카테고리** (디자이너/MD/마케팅/영업/게임/토목/메타버스) OR **학년 자격 명확히 미달** (졸업예정자 한정, 석사 이상 필수)

추가 가중치 (summary와 fit_reason에 반영):
- 화이트리스트 1순위 회사 매칭: fit +1
- 체험형 인턴 / ICT 학점연계 / 추천채용: fit +1 (3학년 진입장벽 낮음)
- 신입 공채인데 학년 자격 borderline: fit -2
- 본인 자력 갭에 정면 충돌 (React/Spring/C++ 필수): fit -2
- 마감 만료라도 매년 반복 회사: fit 그대로 (추적 가치 있음)
- 단 1개 직무만 매칭이고 주력은 배제 직군 (예: 파수가 영업/마케팅 주력 + 소수 보안 SW): fit 5 이하로 강제

summary 형식 (60자 내):
- 형식: "<회사>(<도메인>) <직무> <기간/조건>, <장소>, <매년 반복이면 다음 사이클>"
- 예: "NHN Cloud(1순위) 정규직 전환형 인턴, 분당, 매년 가을 — 2026-09 예상"
- 예: "[D-4 긴급] CJ올리브네트웍스 AI Campus, 클라우드/보안/SW, 10주, 신입공채 면제"

fit_reason 형식 (60자 내):
- 어느 진로 순위에 매칭, 학년 자격, 자력 갭, 채용 형태 한 줄로
- 예: "1순위 클라우드 매칭, 3학년 적격, 추천채용 진입장벽 낮음"
- 예: "PM 3순위 부분 매칭이나 비IT 디바이스 기획, 진로 진전 제한"
"""


@dataclass(frozen=True)
class LLMClassification:
    company_type: str
    role_track: str
    role_specific: str
    year_eligible: tuple[str, ...]
    fit_score: int
    fit_reason: str
    deadline: str
    apply_url: str
    salary: str
    location: str
    duration: str
    summary: str
    raw_error: str = ""


def _safe(d: dict[str, Any], key: str, default: str = "") -> str:
    v = d.get(key)
    if v is None:
        return default
    return str(v)


def _parse_response(text: str) -> LLMClassification:
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        data = cast(dict[str, Any], json.loads(cleaned))
    except json.JSONDecodeError as e:
        return LLMClassification(
            company_type="", role_track="none", role_specific="", year_eligible=(),
            fit_score=0, fit_reason="", deadline="", apply_url="", salary="",
            location="", duration="", summary="", raw_error=f"JSON parse: {e}",
        )
    year_raw = data.get("year_eligible")
    if isinstance(year_raw, list):
        year_tuple = tuple(str(x) for x in year_raw)
    elif isinstance(year_raw, str):
        year_tuple = (year_raw,)
    else:
        year_tuple = ()
    try:
        fit = int(data.get("fit_score", 0))
    except (ValueError, TypeError):
        fit = 0
    return LLMClassification(
        company_type=_safe(data, "company_type"),
        role_track=_safe(data, "role_track", "none"),
        role_specific=_safe(data, "role_specific"),
        year_eligible=year_tuple,
        fit_score=fit,
        fit_reason=_safe(data, "fit_reason"),
        deadline=_safe(data, "deadline"),
        apply_url=_safe(data, "apply_url"),
        salary=_safe(data, "salary"),
        location=_safe(data, "location"),
        duration=_safe(data, "duration"),
        summary=_safe(data, "summary"),
    )


def _build_prompt(subject: str, snippet: str, body: str) -> str:
    body_clipped = (body or snippet)[:5000]
    thesis_block = load_latest_thesis()
    return (
        USER_CONTEXT
        + thesis_block
        + CLASSIFY_INSTRUCTION
        + f"\n\n=== 메일 ===\nSUBJECT: {subject}\n\nSNIPPET: {snippet}\n\nBODY:\n{body_clipped}\n\n=== JSON 응답 (코드블록·설명 금지, JSON만) ==="
    )


def _error(msg: str) -> "LLMClassification":
    return LLMClassification(
        company_type="", role_track="none", role_specific="", year_eligible=(),
        fit_score=0, fit_reason="", deadline="", apply_url="", salary="",
        location="", duration="", summary="", raw_error=msg,
    )


def classify_one_api(subject: str, snippet: str, body: str) -> LLMClassification:
    try:
        from anthropic import Anthropic
    except ImportError:
        return _error("anthropic SDK not installed")
    client = Anthropic()
    prompt_user = f"=== 메일 ===\nSUBJECT: {subject}\n\nSNIPPET: {snippet}\n\nBODY:\n{(body or snippet)[:5000]}\n\n=== JSON 응답 ==="
    try:
        resp = client.messages.create(
            model=MODEL,
            max_tokens=800,
            system=[{"type": "text", "text": USER_CONTEXT + load_latest_thesis() + CLASSIFY_INSTRUCTION, "cache_control": {"type": "ephemeral"}}],
            messages=[{"role": "user", "content": prompt_user}],
        )
        text_blocks = [b.text for b in resp.content if hasattr(b, "text")]
        return _parse_response("".join(text_blocks))
    except Exception as exc:
        return _error(f"API: {exc}")


def classify_one_cli(subject: str, snippet: str, body: str) -> LLMClassification:
    full_prompt = _build_prompt(subject, snippet, body)
    try:
        result = subprocess.run(
            ["claude", "-p", full_prompt, "--model", "claude-haiku-4-5-20251001"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=120,
        )
        if result.returncode != 0:
            return _error(f"CLI exit {result.returncode}: {(result.stderr or '')[:200]}")
        return _parse_response(result.stdout)
    except subprocess.TimeoutExpired:
        return _error("CLI timeout 120s")
    except FileNotFoundError:
        return _error("claude CLI not found in PATH")
    except Exception as exc:
        return _error(f"CLI: {exc}")


def classify_batch(
    items: list[tuple[str, str, str, str]],  # (message_id, subject, snippet, body)
    max_workers: int = 3,
    progress_callback: Any = None,
    backend: str = "auto",  # 'api' | 'cli' | 'auto'
) -> dict[str, LLMClassification]:
    if backend == "auto":
        backend = "api" if os.environ.get("ANTHROPIC_API_KEY") else "cli"
    fn = classify_one_api if backend == "api" else classify_one_cli
    out: dict[str, LLMClassification] = {}
    done = 0
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {
            pool.submit(fn, sub, sni, bod): mid
            for (mid, sub, sni, bod) in items
        }
        for fut in as_completed(futures):
            mid = futures[fut]
            out[mid] = fut.result()
            done += 1
            if progress_callback and done % 5 == 0:
                progress_callback(done, len(items))
    return out
