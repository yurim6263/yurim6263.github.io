# PDF 다시 만들기: powershell -File pdf/build.ps1  (Edge 필요, 인터넷 연결 필요: Pretendard 글꼴)
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$out  = Join-Path (Split-Path -Parent $here) "assets\yurim-lee-ai-data-portfolio.pdf"
& $edge --headless --disable-gpu --no-pdf-header-footer --virtual-time-budget=15000 "--print-to-pdf=$out" ("file:///" + ($here -replace '\\','/') + "/portfolio-print.html")
