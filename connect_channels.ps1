# Connects your YouTube channels to the free Channel Report (read-only), then makes the first report.
#   irm "https://raw.githubusercontent.com/Rigers6969/rigers/claude/sweet-dijkstra-lyzrb5/connect_channels.ps1?v=$(Get-Random)" | iex
# Everything stays in C:\Users\<you>\ChannelReport on this PC.

function Connect-Channels {
    $ErrorActionPreference = "Stop"
    $ProgressPreference = "SilentlyContinue"
    $base = "https://raw.githubusercontent.com/Rigers6969/rigers/claude/sweet-dijkstra-lyzrb5/clip-factory"
    $dir = Join-Path $env:USERPROFILE "ChannelReport"
    New-Item -ItemType Directory -Path $dir -Force | Out-Null

    $py = $null
    foreach ($c in @("python", "py")) {
        try { $v = & $c --version 2>$null; if ("$v" -match "^Python 3") { $py = $c; break } } catch { }
    }
    if (-not $py) {
        Write-Host "Python is missing. Get it from python.org, tick 'Add python.exe to PATH', then paste the code again." -ForegroundColor Yellow
        Start-Process "https://www.python.org/downloads/"
        return
    }

    Write-Host "1/4 Getting the tool..." -ForegroundColor Cyan
    foreach ($f in @("channel_report.py", "connect_channels.py", "channel_report.bat")) {
        Invoke-WebRequest -UseBasicParsing "$base/${f}?v=$(Get-Random)" -OutFile (Join-Path $dir $f)
    }
    & $py -m pip install -q --disable-pip-version-check google-api-python-client google-auth-oauthlib
    if ($LASTEXITCODE -ne 0) { Write-Host "The install failed. Check your internet and paste the code again." -ForegroundColor Yellow; return }

    Write-Host "2/4 Looking for your Google file..." -ForegroundColor Cyan
    $secret = Join-Path $dir "client_secret.json"
    $shown = $false
    while (-not (Test-Path -LiteralPath $secret)) {
        $places = @("Downloads", "Desktop", "ClipFactory", "ClipFactory\clip-factory", "OneDrive\Desktop") | ForEach-Object { Join-Path $env:USERPROFILE $_ }
        $hit = Get-ChildItem -Path $places -Filter "client_secret*.json" -File -ErrorAction SilentlyContinue |
            Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if ($hit) { Copy-Item -LiteralPath $hit.FullName -Destination $secret; Write-Host "Found it." -ForegroundColor Green; break }
        if (-not $shown) {
            $shown = $true
            Write-Host ""
            Write-Host "You need one free file from Google. Do this in the browser:" -ForegroundColor Yellow
            Write-Host " a) Make a project: top bar -> New project -> name it ChannelReport -> Create, then select it."
            Write-Host " b) Get started: any app name, your email, Audience = External, then Create."
            Write-Host " c) Left menu -> Audience -> Publish app -> Confirm."
            Write-Host " d) Left menu -> Clients -> Create client -> Desktop app -> Create -> download the JSON file."
            Write-Host " Leave the file in Downloads. Never send it to anyone."
            Start-Process "https://console.cloud.google.com/auth/overview"
        }
        else { Write-Host "Not in Downloads yet." -ForegroundColor Yellow }
        if ((Read-Host "Press Enter when it is downloaded (or type q to stop)") -eq "q") { return }
    }

    Write-Host "3/4 Turn on YouTube's numbers: press the blue ENABLE button on both pages." -ForegroundColor Cyan
    Write-Host "(Same project at the top. If a page says MANAGE, it is already on.)"
    Start-Process "https://console.cloud.google.com/apis/library/youtube.googleapis.com"
    Start-Process "https://console.cloud.google.com/apis/library/youtubeanalytics.googleapis.com"
    Read-Host "Press Enter when both are on" | Out-Null

    Write-Host "4/4 Connect your channels, one at a time." -ForegroundColor Cyan
    Write-Host "If Google says it hasn't verified this app: Advanced -> Go to the app. Tick every box."
    & $py (Join-Path $dir "connect_channels.py")
    if ($LASTEXITCODE -ne 0) { Write-Host "No channel is connected yet. Paste the code again to retry." -ForegroundColor Yellow; return }

    try {
        $sh = New-Object -ComObject WScript.Shell
        $l = $sh.CreateShortcut((Join-Path ([Environment]::GetFolderPath("Desktop")) "Channel Report.lnk"))
        $l.TargetPath = Join-Path $dir "channel_report.bat"; $l.WorkingDirectory = $dir; $l.Save()
    } catch { }
    & $py (Join-Path $dir "channel_report.py")
    Write-Host ""
    Write-Host "Done. The report is copied: go to Claude and press Ctrl+V." -ForegroundColor Green
    Write-Host "Next time just double-click 'Channel Report' on the Desktop."
}
Connect-Channels
