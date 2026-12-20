# Puts all your YouTube videos into ONE folder on your PC: a folder per channel, each with
# "Shorts" and "Long videos", and a folder per video:   C:\Users\<you>\YouTube Videos
# The folder is pinned on the first page of File Explorer, and there is a "YouTube Videos" icon on the Desktop.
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

# the posting plan from Dec 21 2026 to Mar 20 2027 (Albania time)
$Plan = @(
    @("1 What If Lab", "3 Shorts every day: 9:00, 15:00, 21:00", "2 long videos a week: Wednesday and Sunday 18:00"),
    @("2 How They Profit", "3 Shorts every day: 9:00, 15:00, 21:00", "2 long videos a week: Wednesday and Sunday 18:00"),
    @("3 The Forgotten Lab", "3 Shorts every day: 9:00, 15:00, 21:00", "2 long videos a week: Wednesday and Sunday 18:00")
)
$WIL = Join-Path "1 What If Lab" "Shorts"
$HTP = Join-Path "2 How They Profit" "Long videos"
$HTPS = Join-Path "2 How They Profit" "Shorts"
$FL = Join-Path "3 The Forgotten Lab" "Long videos"
$FLS = Join-Path "3 The Forgotten Lab" "Shorts"
$PT = "4 Paper Trail - switched off"
$OTHER = "5 Other Shorts - no channel"
# the folder names used before (zip files sent earlier still use them) -> where they go now
$OldNames = @{
    "1 What If Lab - a Short every day 7 pm" = $WIL
    "2 How They Profit - every Sunday 6 pm" = $HTP
    "3 The Forgotten Lab - every Wednesday 5 pm" = $FL
    "4 Paper Trail - channel switched off" = $PT
}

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
    @("Forgotten_Lab_Milgram", $FLS, "Milgram"),
    @("Forgotten_Lab_Radium_Girls", $FLS, "Radium Girls"),
    @("Forgotten_Lab_Tardigrades", $FLS, "Tardigrades"),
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

function Map-Rel($rel) {
    # a path inside a zip -> the path in the new folder layout
    $parts = @($rel -split '[\\/]')
    if ($OldNames.ContainsKey($parts[0])) {
        $parts[0] = $OldNames[$parts[0]]
        if ($parts.Count -ge 3 -and $parts[1] -eq "Extra Shorts (older)") { $parts[0] = $FLS; $parts = @($parts[0]) + $parts[2..($parts.Count - 1)] }
    }
    return ($parts -join [IO.Path]::DirectorySeparatorChar)
}

function Move-OldFolders {
    # folders made by the older version of this script -> the new layout (nothing is deleted)
    foreach ($old in @($OldNames.Keys)) {
        $src = Join-Path $Root $old
        if (-not (Test-Path -LiteralPath $src)) { continue }
        foreach ($d in @(Get-ChildItem -LiteralPath $src -Directory)) {
            $to = Join-Path $Root $OldNames[$old]
            if ($d.Name -eq "Extra Shorts (older)") {
                foreach ($e in @(Get-ChildItem -LiteralPath $d.FullName -Directory)) {
                    $t = Join-Path (Join-Path $Root $FLS) $e.Name
                    if (-not (Test-Path -LiteralPath $t)) { Move-Item -LiteralPath $e.FullName -Destination $t }
                }
                if (-not @(Get-ChildItem -LiteralPath $d.FullName -Force)) { Remove-Item -LiteralPath $d.FullName -Force }
                continue
            }
            $t = Join-Path $to $d.Name
            if (-not (Test-Path -LiteralPath $t)) { Move-Item -LiteralPath $d.FullName -Destination $t }
        }
        foreach ($f in @(Get-ChildItem -LiteralPath $src -File)) {
            $t = Join-Path (Join-Path $Root $OldNames[$old]) $f.Name
            if (-not (Test-Path -LiteralPath $t)) { Move-Item -LiteralPath $f.FullName -Destination $t }
        }
        if (-not @(Get-ChildItem -LiteralPath $src -Force)) { Remove-Item -LiteralPath $src -Force }
    }
}

function Pin-Home {
    # pin the folder on the first page of File Explorer (Quick access / Home)
    try {
        $sh = New-Object -ComObject Shell.Application
        $qa = $sh.Namespace("shell:::{679f85cb-0220-4080-b29b-5540cc05aab6}")
        if ($qa) { foreach ($i in @($qa.Items())) { if ($i.Path -eq $Root) { return $true } } }
        $sh.Namespace($Root).Self.InvokeVerb("pintohome")
        return $true
    } catch { return $false }
}

function Write-Plan {
    $lines = @("POSTING PLAN - from today to March 20, 2027 (Albania time)", "")
    foreach ($p in $Plan) { $lines += $p[0]; $lines += "   Shorts: " + $p[1]; $lines += "   Long videos: " + $p[2]; $lines += "" }
    $lines += "Each video folder has the video, the cover picture and UPLOAD.txt (title, description, tags)."
    $lines += "After you post a video, put POSTED at the start of its folder name."
    $lines += "You upload every video yourself in YouTube Studio. Altered or synthetic content: Yes."
    Set-Content -LiteralPath (Join-Path $Root "POSTING PLAN.txt") -Value $lines -Encoding UTF8
}

function Zip-HasNew($path) {
    # true if the zip holds a video that isn't in the folder yet (so a zip is never unzipped twice)
    try { $za = [System.IO.Compression.ZipFile]::OpenRead($path) } catch { return $true }
    try {
        foreach ($e in $za.Entries) {
            $parts = $e.FullName -split '/'
            if ($parts.Count -ge 4 -and $parts[0] -eq "YouTube Videos" -and $parts[-1]) {
                $vid = $parts[-2]
                $chan = Split-Path (Map-Rel (($parts[1..($parts.Count - 2)]) -join [IO.Path]::DirectorySeparatorChar)) -Parent
                $m = [regex]::Match($vid, '^(Day \d+ - |\d+ - )')
                $start = if ($m.Success) { $m.Value } else { $vid }
                if (-not (Has-Video $chan $start)) { return $true }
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
    foreach ($c in @($WIL, $HTP, $HTPS, $FL, $FLS, (Join-Path "1 What If Lab" "Long videos"), $PT, $OTHER)) { New-Item -ItemType Directory -Path (Join-Path $Root $c) -Force | Out-Null }
    Move-OldFolders
    Write-Plan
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
            $rel = Map-Rel ($f.FullName.Substring($inner.Length).TrimStart('\', '/'))
            $dst = Join-Path $Root $rel
            # a video that is already there (maybe renamed to "POSTED ...") is not put in twice
            $vidDir = Split-Path $dst -Parent
            $chanRel = (Split-Path $vidDir -Parent).Substring($Root.Length).TrimStart('\', '/')
            $m = [regex]::Match((Split-Path $vidDir -Leaf), '^(Day \d+ - |\d+ - )')
            if ($m.Success -and $chanRel -and -not (Test-Path -LiteralPath $vidDir) -and (Has-Video $chanRel $m.Value)) { continue }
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
    $pinned = Pin-Home

    Say ""
    Say "Done. Your folder: $Root" Green
    if ($pinned) { Say "It is pinned on the first page of File Explorer (Home / Quick access)." Green }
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
    Say "Open 'POSTING PLAN.txt' in the folder for the posting times." Cyan
    Start-Process explorer.exe -ArgumentList "`"$Root`""
} catch {
    Say ""
    Say "Something went wrong:" Red
    Say $_.Exception.Message Red
    Say ("Where: " + $_.InvocationInfo.ScriptLineNumber + " | " + $_.InvocationInfo.Line.Trim()) DarkGray
    Say "Send a screenshot of this window to Claude." Yellow
}
