# Puts all your YouTube videos into ONE folder on your PC, with a folder per channel
# and a folder per video:   C:\Users\<you>\YouTube Videos   (+ a "YouTube Videos" icon on the Desktop)
#
# 1. Download the "YouTube Videos - ....zip" files Claude sent you (they land in Downloads).
# 2. Run in PowerShell:
#    irm "https://raw.githubusercontent.com/Rigers6969/rigers/claude/sweet-dijkstra-lyzrb5/get_videos.ps1?v=$(Get-Random)" | iex
#
# It unzips them into the channel folders and adds the older Shorts that came with Wayne Factory.
# Run it again whenever new zip files come: only new things are added. Nothing is ever deleted.

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
$Branch = "claude/sweet-dijkstra-lyzrb5"
$Raw = "https://raw.githubusercontent.com/Rigers6969/rigers/$Branch"
$Home2 = $env:USERPROFILE
$Root = Join-Path $Home2 "YouTube Videos"

$WIL = "1 What If Lab - a Short every day 7 pm"
$HTP = "2 How They Profit - every Sunday 6 pm"
$FL = "3 The Forgotten Lab - every Wednesday 5 pm"
$PT = "4 Paper Trail - channel switched off"
$OTHER = "5 Other Shorts - no channel"

# the videos made so far: channel folder, how its folder starts, and the zip it comes in
$Videos = @(
    @($WIL, "Day 01 - ", "YouTube Videos - What If Lab Days 1-4"),
    @($WIL, "Day 02 - ", "YouTube Videos - What If Lab Days 1-4"),
    @($WIL, "Day 03 - ", "YouTube Videos - What If Lab Days 1-4"),
    @($WIL, "Day 04 - ", "YouTube Videos - What If Lab Days 1-4"),
    @($WIL, "Day 05 - ", "YouTube Videos - What If Lab Days 5-8"),
    @($WIL, "Day 06 - ", "YouTube Videos - What If Lab Days 5-8"),
    @($WIL, "Day 07 - ", "YouTube Videos - What If Lab Days 5-8"),
    @($WIL, "Day 08 - ", "YouTube Videos - What If Lab Days 5-8"),
    @($HTP, "01 - ", "YouTube Videos - How They Profit 01"),
    @($FL, "01 - ", "YouTube Videos - Forgotten Lab 01")
)

# the older Shorts (in the ready_videos folder of Wayne Factory): file name -> channel folder, video folder
$OldShorts = @(
    @("Forgotten_Lab_Milgram", "$FL\Extra Shorts (older)", "Milgram"),
    @("Forgotten_Lab_Radium_Girls", "$FL\Extra Shorts (older)", "Radium Girls"),
    @("Forgotten_Lab_Tardigrades", "$FL\Extra Shorts (older)", "Tardigrades"),
    @("Paper_Trail_340M_Typo", $PT, "340M Typo"),
    @("Paper_Trail_Apple_800", $PT, "Apple 800"),
    @("Paper_Trail_Binance_Heist", $PT, "Binance Heist"),
    @("Paper_Trail_Costco_Hot_Dog", $PT, "Costco Hot Dog"),
    @("Paper_Trail_Eiffel_Tower", $PT, "Eiffel Tower"),
    @("Paper_Trail_Fake_Country", $PT, "Fake Country"),
    @("Paper_Trail_Lottery_Couple", $PT, "Lottery Couple"),
    @("Paper_Trail_McDonalds", $PT, "McDonalds"),
    @("Paper_Trail_Ponzi", $PT, "Ponzi"),
    @("History_Emu_War", $OTHER, "Emu War"),
    @("Islam_Qarawiyyin", $OTHER, "Qarawiyyin")
)

function Say($text, $color = "Gray") { Write-Host $text -ForegroundColor $color }

function Get-Downloads {
    # Windows lets people move the Downloads folder, so ask Windows where it is
    try {
        $key = Get-ItemProperty -Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders" -ErrorAction Stop
        $p = $key."{374DE290-123F-4565-9164-39C4925E467B}"
        if ($p) {
            $p = [Environment]::ExpandEnvironmentVariables($p)
            if (Test-Path -LiteralPath $p) { return $p }
        }
    } catch { }
    return (Join-Path $Home2 "Downloads")
}

function Has-Video($chan, $start) {
    # true if the channel folder has a folder for this video (also when "POSTED" was put in front of its name)
    $dir = Join-Path $Root $chan
    if (-not (Test-Path -LiteralPath $dir)) { return $false }
    $hit = @(Get-ChildItem -LiteralPath $dir -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -like "*$start*" })
    return ($hit.Count -gt 0)
}

function Zip-HasNew($path) {
    # true if the zip holds a video that isn't in the folder yet (so a zip is never unzipped twice)
    try { $za = [System.IO.Compression.ZipFile]::OpenRead($path) } catch { return $true }
    try {
        foreach ($e in $za.Entries) {
            $parts = $e.FullName -split '/'
            if ($parts.Count -ge 4 -and $parts[0] -eq "YouTube Videos") {
                $m = [regex]::Match($parts[2], '^(Day \d+ - |\d+ - )')
                $start = if ($m.Success) { $m.Value } else { $parts[2] }
                if (-not (Has-Video $parts[1] $start)) { return $true }
            }
        }
        return $false
    } finally { $za.Dispose() }
}

function Put-File($src, $dst) {
    # hard link = no extra space on the disk; a normal copy if that doesn't work
    if (Test-Path -LiteralPath $dst) { return }
    New-Item -ItemType Directory -Path (Split-Path $dst -Parent) -Force | Out-Null
    try { New-Item -ItemType HardLink -Path $dst -Target $src -ErrorAction Stop | Out-Null }
    catch { Copy-Item -LiteralPath $src -Destination $dst -Force }
}

function Find-ReadyVideos {
    $first = "Forgotten_Lab_Milgram_SHORT.mp4"
    foreach ($c in @((Join-Path $Home2 "WayneFactory\ready_videos"), (Join-Path $Home2 "Documents\rigers\ready_videos"))) {
        if (Test-Path -LiteralPath (Join-Path $c $first)) { return $c }
    }
    foreach ($d in @(Get-ChildItem -LiteralPath $Home2 -Directory -ErrorAction SilentlyContinue |
                     Where-Object { $_.Name -notin @("AppData", "Application Data", "Local Settings", "YouTube Videos") })) {
        $hit = Get-ChildItem -LiteralPath $d.FullName -Recurse -Depth 5 -Filter $first -File -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($hit) { return $hit.Directory.FullName }
    }
    return $null
}

function Make-Shortcut($name, $target) {
    try {
        $desk = [Environment]::GetFolderPath("Desktop")
        $sh = New-Object -ComObject WScript.Shell
        $lnk = $sh.CreateShortcut((Join-Path $desk "$name.lnk"))
        $lnk.TargetPath = $target
        $lnk.Save()
        return $true
    } catch { return $false }
}

try {
    Say ""
    Say "YouTube Videos - putting your videos into channel folders" Cyan
    New-Item -ItemType Directory -Path $Root -Force | Out-Null
    foreach ($c in @($WIL, $HTP, $FL, $PT, $OTHER)) { New-Item -ItemType Directory -Path (Join-Path $Root $c) -Force | Out-Null }
    Add-Type -AssemblyName System.IO.Compression.FileSystem

    # 1. the zip files Claude sent (Downloads, Desktop or Documents)
    $places = @((Get-Downloads), [Environment]::GetFolderPath("Desktop"), [Environment]::GetFolderPath("MyDocuments")) | Select-Object -Unique
    $zips = @()
    foreach ($p in $places) {
        if ($p -and (Test-Path -LiteralPath $p)) {
            $zips += @(Get-ChildItem -LiteralPath $p -File -Filter "*.zip" -ErrorAction SilentlyContinue |
                       Where-Object { $_.Name -like "YouTube*Videos*" })
        }
    }
    $unzipped = 0
    foreach ($z in ($zips | Sort-Object LastWriteTime)) {
        if (-not (Zip-HasNew $z.FullName)) { continue }
        Say "Unzipping $($z.Name) ..." Cyan
        $tmp = Join-Path $env:TEMP "_yt_videos_tmp"
        if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp -Recurse -Force }
        try {
            Expand-Archive -LiteralPath $z.FullName -DestinationPath $tmp -Force
        } catch {
            Say "  This zip seems broken or not fully downloaded: $($z.Name). Download it again." Yellow
            continue
        }
        $inner = Join-Path $tmp "YouTube Videos"
        if (-not (Test-Path -LiteralPath $inner)) { $inner = $tmp }
        $inner = (Get-Item -LiteralPath $inner).FullName.TrimEnd('\', '/')
        foreach ($f in @(Get-ChildItem -LiteralPath $inner -Recurse -File)) {
            $rel = $f.FullName.Substring($inner.Length).TrimStart('\', '/')
            $dst = Join-Path $Root $rel
            # a video that is already there (maybe renamed to "POSTED ...") is not put in twice
            $parts = $rel -split '[\\/]'
            if ($parts.Count -ge 3) {
                $vid = $parts[1]
                $m = [regex]::Match($vid, '^(Day \d+ - |\d+ - )')
                $chanDir = Join-Path $Root $parts[0]
                $vidDir = Join-Path $chanDir $vid
                if ($m.Success -and -not (Test-Path -LiteralPath $vidDir) -and (Has-Video $parts[0] $m.Value)) { continue }
            }
            New-Item -ItemType Directory -Path (Split-Path $dst -Parent) -Force | Out-Null
            if (Test-Path -LiteralPath $dst) { Remove-Item -LiteralPath $dst -Force }
            Move-Item -LiteralPath $f.FullName -Destination $dst
        }
        Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue
        $unzipped++
    }

    # 2. the older Shorts: from Wayne Factory on this PC, or from GitHub if it's not here
    Say "Looking for the older Shorts on this PC..." Cyan
    $ready = Find-ReadyVideos
    $added = 0; $saidDl = $false
    foreach ($o in $OldShorts) {
        $name = $o[0]; $dir = Join-Path (Join-Path $Root $o[1]) $o[2]
        if ((Test-Path -LiteralPath $dir) -or (Has-Video $o[1] $o[2])) { continue }
        $files = @(@("${name}_SHORT.mp4", "$($o[2]).mp4"), @("${name}_COVER.jpg", "cover.jpg"), @("${name}_UPLOAD.txt", "UPLOAD.txt"))
        $tmpDir = "$dir.part"
        New-Item -ItemType Directory -Path $tmpDir -Force | Out-Null
        foreach ($f in $files) {
            $dst = Join-Path $tmpDir $f[1]
            if ($ready -and (Test-Path -LiteralPath (Join-Path $ready $f[0]))) { Put-File (Join-Path $ready $f[0]) $dst }
            elseif (-not (Test-Path -LiteralPath $dst)) {
                if (-not $saidDl) { Say "Downloading the older Shorts from GitHub (up to 200 MB)..." Cyan; $saidDl = $true }
                Invoke-WebRequest -Uri "$Raw/ready_videos/$($f[0])" -OutFile "$dst.download" -UseBasicParsing
                Move-Item -LiteralPath "$dst.download" -Destination $dst
            }
        }
        Rename-Item -LiteralPath $tmpDir -NewName (Split-Path $dir -Leaf)
        $added++
    }

    # 3. what is there now, and what is still missing
    $have = 0; $missing = @()
    foreach ($v in $Videos) {
        if (Has-Video $v[0] $v[1]) { $have++ } elseif ($missing -notcontains $v[2]) { $missing += $v[2] }
    }
    $ok = Make-Shortcut "YouTube Videos" $Root

    Say ""
    Say "Done. Your folder: $Root" Green
    if ($ok) { Say "On your Desktop: 'YouTube Videos' opens it." Green }
    Say "  New videos in their channel folders: $have of $($Videos.Count)"
    if ($unzipped) { Say "  Zip files unzipped now: $unzipped" }
    if ($added) { Say "  Older Shorts added now: $added" }
    if ($missing.Count) {
        Say ""
        Say "Still missing - download these zip files from the Claude chat, then run this again:" Yellow
        foreach ($m in $missing) { Say "  $m.zip" Yellow }
    } elseif ($unzipped) {
        Say "You can delete the 'YouTube Videos - ...zip' files in Downloads now (everything is in the folder)." DarkGray
    }
    Say ""
    Say "Open START HERE.txt in the folder for the posting calendar." Cyan
    Start-Process explorer.exe -ArgumentList "`"$Root`""
} catch {
    Say ""
    Say "Something went wrong:" Red
    Say $_.Exception.Message Red
    Say ("Where: " + $_.InvocationInfo.ScriptLineNumber + " | " + $_.InvocationInfo.Line.Trim()) DarkGray
    Say "Send a screenshot of this window to Claude." Yellow
}
