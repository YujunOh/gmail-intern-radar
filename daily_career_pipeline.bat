@echo off
REM ============================================================
REM Daily Career Pipeline — Phase 1 → 2 → 4 일괄
REM Phase 1: 최근 14일 Claude 세션에서 자소서·진로 메시지 추출
REM Phase 2: Claude Haiku로 진로 기조 합성 (5축 + 강점/배제/고민)
REM Phase 4: Gmail sweep + 진로 기조 반영 LLM 분류 + 이번 주 추천 Top 5
REM
REM 총 소요: 약 55~70분
REM   - Phase 1: 1~2분
REM   - Phase 2: 25~30분 (Haiku CLI 호출 30회)
REM   - Phase 4 (sweep): 25~30분 (LLM 60건)
REM ============================================================

setlocal
chcp 65001 >nul
cd /d "%~dp0"

if not exist "credentials.json" (
    echo [ERROR] credentials.json 없음. README_gmail_api.md 참고.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo Daily Career Pipeline
echo 시작: %DATE% %TIME%
echo ============================================================

echo.
echo [Phase 1/3] 세션 자소서·진로 메시지 추출 (14일 윈도우)
echo ------------------------------------------------------------
python scan_career_sessions.py --days 14 --min-kw-hits 5
if errorlevel 1 (
    echo [ERROR] Phase 1 실패
    pause
    exit /b 1
)

echo.
echo [Phase 2/3] Claude Haiku로 진로 기조 합성 (~25분)
echo ------------------------------------------------------------
python synthesize_career_thesis.py --max-sessions 30
if errorlevel 1 (
    echo [ERROR] Phase 2 실패
    pause
    exit /b 1
)

echo.
echo [Phase 3/3] Gmail sweep + 진로 기조 반영 LLM 분류 (~25분)
echo ------------------------------------------------------------
python gmail_intern_radar.py --days 60 --max-per-label 500 --deep 80 --top 50 --llm 20
if errorlevel 1 (
    echo [ERROR] Phase 3 sweep 실패
    pause
    exit /b 1
)

echo.
echo ============================================================
echo Pipeline 완료: %DATE% %TIME%
echo ============================================================
echo.
echo 결과:
echo   1. 진로 기조: %USERPROFILE%\AI_NIGHT_SHIFT\career_thesis_<오늘>\02_thesis.md
echo   2. Gmail sweep: reports\<오늘>_d60.md
echo      - "🎯 이번 주 추천 Top 5" 섹션이 핵심 액션 리스트
echo.
start "" "reports"
start "" "%USERPROFILE%\AI_NIGHT_SHIFT"
pause
