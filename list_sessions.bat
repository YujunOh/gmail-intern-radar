@echo off
REM 최근 세션 목록 (UUID + mtime + 첫 prompt 발췌)
chcp 65001 >nul
cd /d "%USERPROFILE%"

powershell -NoProfile -Command ^
"Get-ChildItem -Path '%USERPROFILE%\.claude\projects' -Recurse -Filter '*.jsonl' -ErrorAction SilentlyContinue ^
| Where-Object { $_.FullName -notmatch 'subagents' } ^
| Sort-Object LastWriteTime -Descending ^
| Select-Object -First 30 ^
| ForEach-Object { ^
    $first_user = (Get-Content $_.FullName -TotalCount 200 | Select-String '\"type\":\"user\"' | Select-Object -First 1).Line; ^
    $preview = if ($first_user) { ($first_user -replace '.*\"text\":\"([^\"]{0,80}).*', '$1') } else { '(no user msg)' }; ^
    '{0:yyyy-MM-dd HH:mm} | {1} | {2}' -f $_.LastWriteTime, $_.BaseName, $preview ^
}"

echo.
pause
