<#
setup_go2air.ps1 - installs the Unitree Go2 Air scripts (twin, Quest race, controls) on a Windows laptop.

What it does
  1. Installs what is missing with winget: Python PY_VERSION, Git, (optional) Android platform tools (adb).
  2. Clones (or updates) every repo in REPOS from github.com/GITHUB_USER into BASE_DIR, side by side.
     Repos that are not on GitHub (yet) are skipped and listed at the end.
  3. Downloads the MuJoCo Menagerie Go2 model (only that folder, pinned commit) into the twin repo.
  4. Makes ONE shared virtual environment VENV_DIR and installs every repo's requirements.txt
     (+ EXTRA_PACKAGES), so all scripts run with  <VENV_DIR>\Scripts\python.exe
  5. Optional: a firewall rule for the Quest race over Wi-Fi (asks for admin once) and a
     "Go2 Race" desktop shortcut that starts the race with the digital twin (race_launcher.py).
  Run it again any time: it updates the repos and the packages.

Run (PowerShell, in the folder where this file is):
  powershell -NoProfile -ExecutionPolicy Bypass -File setup_go2air.ps1
  or double-click setup_go2air.bat
Inputs   : the master values below (edit them before running).
Outputs  : BASE_DIR\<repos>, BASE_DIR\.venv, setup log BASE_DIR\setup_go2air.log, desktop shortcut.
Requires : Windows 10/11 with winget (App Installer), internet.
Limits   : untested on a real Windows machine so far. Python 3.13 is used because pyaudio
           (needed by unitree_webrtc_connect) has no Windows wheel for 3.14 yet.

Author: Emma L. D. Lieker, 2026-12-11, Version 1.0.0
#>

# =============================================================================
# MASTER VALUES  (edit only this block)
# =============================================================================
$GITHUB_USER      = "emmalieker"
$BASE_DIR         = Join-Path $env:USERPROFILE "Robotics"      # all repos side by side (the scripts expect that)
$PY_VERSION       = "3.13"                                     # newest Python with Windows wheels for everything
$VENV_DIR         = Join-Path $BASE_DIR ".venv"                # one shared environment for all repos
$REPOS = @(                                                    # Go2 Air repos (TurtleBot3 + R1 left out on purpose)
    "unitree-go2air-digital-twin",
    "unitree-go2air-race-metaquest3",
    "unitree-go2air-control-metaquest3-handheld",
    "unitree-go2air-control-metaquest3-gyro",
    "unitree-go2air-control-metaquest3-gaze",
    "unitree-go2air-control-metaquestpro-gaze",
    "unitree-go2air-control-keyboard",
    "unitree-go2air-control-gestures",
    "unitree-go2air-control-voice",
    "unitree-go2air-control-follow-ball",
    "unitree-go2air-control-follow-ball-lite",
    "unitree-go2air-lidar"
)
$MENAGERIE_REPO   = "https://github.com/google-deepmind/mujoco_menagerie.git"
$MENAGERIE_COMMIT = "79a68d43c43bf2a2b281495be4c0fe7759506db2" # the commit the twin was built with
$MENAGERIE_PART   = "unitree_go2"                              # only the Go2 model folder is downloaded
$EXTRA_PACKAGES   = @("segno", "cryptography")                 # race projector QR codes; Wi-Fi certificates without openssl
$REAL_DOG_LIB     = $true                                      # also install unitree_webrtc_connect (real dog)
$UPDATE_EXISTING  = $true                                      # git pull repos that are already there
$INSTALL_GIT      = $true                                      # winget Git.Git if git is missing
$INSTALL_ADB      = $true                                      # winget Google.PlatformTools (Quest over USB cable)
$FIREWALL_RULE    = $true                                      # allow the race's Wi-Fi ports (private networks only)
$FIREWALL_PORTS   = "8448,8458,8472,8482"                      # race menus P1/P2 + steering pages P1/P2
$DESKTOP_SHORTCUT = $true                                      # "Go2 Race" on the desktop
# =============================================================================

$ErrorActionPreference = "Continue"   # native tools (git, pip) report errors by exit code; checked below
$PY_TAG  = $PY_VERSION -replace "\.", ""
$LOG     = Join-Path $BASE_DIR "setup_go2air.log"
$skipped = @(); $failed = @()
New-Item -ItemType Directory -Force -Path $BASE_DIR | Out-Null
Start-Transcript -Path $LOG -Append | Out-Null

function Say($t) { Write-Host "`n=== $t ===" -ForegroundColor Cyan }
function Have($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function Refresh-Path { $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" +
                                    [Environment]::GetEnvironmentVariable("Path", "User") }
function Winget($id) {
    if (-not (Have "winget")) { throw "winget not found: install 'App Installer' from the Microsoft Store, then run again." }
    winget install -e --id $id --scope user --accept-package-agreements --accept-source-agreements --silent
    if ($LASTEXITCODE -ne 0) { winget install -e --id $id --accept-package-agreements --accept-source-agreements --silent }
    Refresh-Path
}

# ---- 1. tools ----
Say "1/5 Tools (Python $PY_VERSION, Git, adb)"
$PY = $null
foreach ($c in @((Join-Path $env:LOCALAPPDATA "Programs\Python\Python$PY_TAG\python.exe"),
                 (Join-Path $env:ProgramFiles "Python$PY_TAG\python.exe"))) { if (Test-Path $c) { $PY = $c } }
if (-not $PY -and (Have "py")) { try { $PY = (& py "-$PY_VERSION" -c "import sys; print(sys.executable)") } catch { $PY = $null } }
if (-not $PY) {
    Write-Host "Installing Python $PY_VERSION ..."
    Winget "Python.Python.$PY_VERSION"
    $PY = Join-Path $env:LOCALAPPDATA "Programs\Python\Python$PY_TAG\python.exe"
    if (-not (Test-Path $PY)) { $PY = Join-Path $env:ProgramFiles "Python$PY_TAG\python.exe" }
}
if (-not (Test-Path $PY)) { throw "Python $PY_VERSION not found after install. Install it from python.org, then run again." }
Write-Host "Python: $PY"
if (-not (Have "git")) {
    if (-not $INSTALL_GIT) { throw "git not found (INSTALL_GIT is off)." }
    Write-Host "Installing Git ..."; Winget "Git.Git"
    if (-not (Have "git")) { $env:Path += ";$env:ProgramFiles\Git\cmd" }
}
if ($INSTALL_ADB -and -not (Have "adb")) { Write-Host "Installing adb (Android platform tools) ..."; Winget "Google.PlatformTools" }

# ---- 2. repos ----
Say "2/5 Repos from github.com/$GITHUB_USER into $BASE_DIR"
foreach ($r in $REPOS) {
    $dir = Join-Path $BASE_DIR $r
    if (Test-Path (Join-Path $dir ".git")) {
        if ($UPDATE_EXISTING) { Write-Host "update $r"; git -C $dir pull --ff-only; if ($LASTEXITCODE -ne 0) { $failed += "$r (git pull)" } }
        continue
    }
    if (Test-Path $dir) { Write-Host "$r exists but is not a git clone: left as it is"; continue }
    git ls-remote "https://github.com/$GITHUB_USER/$r.git" HEAD 2>$null | Out-Null
    if ($LASTEXITCODE -ne 0) { Write-Host "skip $r (not on GitHub yet)"; $skipped += $r; continue }
    Write-Host "clone $r"; git clone "https://github.com/$GITHUB_USER/$r.git" $dir
    if ($LASTEXITCODE -ne 0) { $failed += "$r (git clone)" }
}

# ---- 3. Go2 model (MuJoCo Menagerie, one folder, pinned) ----
Say "3/5 Go2 model (MuJoCo Menagerie $MENAGERIE_PART @ $($MENAGERIE_COMMIT.Substring(0,8)))"
$twin = Join-Path $BASE_DIR "unitree-go2air-digital-twin"
if (Test-Path $twin) {
    $men = Join-Path $twin "mujoco_menagerie"
    if (-not (Test-Path (Join-Path $men "$MENAGERIE_PART\scene.xml"))) {
        if (-not (Test-Path (Join-Path $men ".git"))) { git clone --filter=blob:none --no-checkout $MENAGERIE_REPO $men }
        git -C $men sparse-checkout set $MENAGERIE_PART
        git -C $men checkout $MENAGERIE_COMMIT
        if ($LASTEXITCODE -ne 0) { $failed += "mujoco_menagerie" }
    } else { Write-Host "already there" }
} else { Write-Host "twin repo missing: skipped" }

# ---- 4. shared virtual environment + packages ----
Say "4/5 Python packages into $VENV_DIR"
if (-not (Test-Path (Join-Path $VENV_DIR "Scripts\python.exe"))) { & $PY -m venv $VENV_DIR }
$VPY = Join-Path $VENV_DIR "Scripts\python.exe"
& $VPY -m pip install --upgrade pip
foreach ($r in $REPOS) {
    $req = Join-Path (Join-Path $BASE_DIR $r) "requirements.txt"
    if (Test-Path $req) {
        Write-Host "requirements of $r"
        $lines = Get-Content $req | Where-Object { $_ -notmatch "^\s*unitree_webrtc_connect" -or $REAL_DOG_LIB }
        $tmp = New-TemporaryFile; Set-Content $tmp $lines
        & $VPY -m pip install -r $tmp; if ($LASTEXITCODE -ne 0) { $failed += "$r (pip)" }
        Remove-Item $tmp
    }
}
$extra = @($EXTRA_PACKAGES); if ($REAL_DOG_LIB) { $extra += "unitree_webrtc_connect" }
& $VPY -m pip install @extra; if ($LASTEXITCODE -ne 0) { $failed += "extra packages (pip)" }

# ---- 5. firewall + shortcut ----
Say "5/5 Firewall rule + desktop shortcut"
if ($FIREWALL_RULE) {
    $name = "Go2 Quest race"
    if (-not (Get-NetFirewallRule -DisplayName $name -ErrorAction SilentlyContinue)) {
        $cmd = "New-NetFirewallRule -DisplayName '$name' -Direction Inbound -Action Allow -Protocol TCP -LocalPort $FIREWALL_PORTS -Profile Private"
        Write-Host "Windows asks for admin once (firewall rule for ports $FIREWALL_PORTS, private networks only)."
        try { Start-Process powershell -Verb RunAs -Wait -ArgumentList "-NoProfile -Command $cmd" }
        catch { $failed += "firewall rule (run as admin: $cmd)" }
    } else { Write-Host "firewall rule already there" }
}
$race = Join-Path $BASE_DIR "unitree-go2air-race-metaquest3"
if ($DESKTOP_SHORTCUT -and (Test-Path (Join-Path $race "race_launcher.py"))) {
    $lnk = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath("Desktop")) "Go2 Race.lnk"))
    $lnk.TargetPath = $VPY; $lnk.Arguments = "race_launcher.py"; $lnk.WorkingDirectory = $race
    $lnk.Description = "Go2 Quest race with the digital twin (projector page opens in the browser)"; $lnk.Save()
    Write-Host "desktop shortcut 'Go2 Race' made"
}

# ---- summary ----
Say "Done"
Write-Host "Python for every script:  $VPY"
Write-Host "Race (twin):              double-click 'Go2 Race' on the desktop, or:"
Write-Host "                          cd `"$race`"; & `"$VPY`" race_launcher.py"
Write-Host "Other scripts (twin):     cd <repo>; & `"$VPY`" run_with_twin.py"
if ($skipped) { Write-Host "Not on GitHub yet (skipped): $($skipped -join ', ')" -ForegroundColor Yellow }
if ($failed)  { Write-Host "Problems: $($failed -join '; ')" -ForegroundColor Red }
Write-Host "Log: $LOG"
Stop-Transcript | Out-Null
