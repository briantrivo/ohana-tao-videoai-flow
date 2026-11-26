# ==============================================================================
# BỘ CÀI ĐẶT TỰ ĐỘNG SKILL TAO_VIDEOAI_FLOW (v2.0) CHO GOOGLE ANTIGRAVITY
# ==============================================================================

Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host "   CAI DAT SKILL: TAO_VIDEOAI_FLOW v2.0 CHO GOOGLE ANTIGRAVITY   " -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Cyan

# 1. Kiem tra Python
Write-Host "`n[1/4] Kiem tra moi truong Python..." -ForegroundColor Yellow
if (!(Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "[LOI] Khong tim thay Python tren he thong!" -ForegroundColor Red
    Write-Host "Vui long cai dat Python 3.10 tro len tai: https://www.python.org/downloads/" -ForegroundColor White
    Exit 1
}
$pyVersion = python --version
Write-Host "-> Da tim thay $pyVersion" -ForegroundColor Green

# 2. Cai dat cac thu vien can thiet
Write-Host "`n[2/4] Cai dat thu vien Python phu thuoc (requirements.txt)..." -ForegroundColor Yellow
pip install -r "$PSScriptRoot\requirements.txt"

# 3. Cai dat Playwright Browser
Write-Host "`n[3/4] Khoi tao trinh duyet tu dong Playwright..." -ForegroundColor Yellow
playwright install chromium

# 4. Dang ky vao Antigravity Skills Global Config
Write-Host "`n[4/4] Dang ky Skill & Agent vao thu muc Antigravity Global..." -ForegroundColor Yellow
$targetGlobalDir = "$HOME\.gemini\config\skills\tao-videoai-flow"

if ($PSScriptRoot -ne $targetGlobalDir) {
    if (!(Test-Path $targetGlobalDir)) {
        New-Item -ItemType Directory -Path $targetGlobalDir -Force | Out-Null
    }
    Get-ChildItem -Path $PSScriptRoot -Exclude ".git","config.json" | Copy-Item -Destination $targetGlobalDir -Recurse -Force
    Write-Host "-> Da sao chep skill vao: $targetGlobalDir" -ForegroundColor Green
} else {
    Write-Host "-> Skill da nam san tai: $targetGlobalDir" -ForegroundColor Green
}

$cfgFile = "$targetGlobalDir\config.json"
$cfgEx = "$targetGlobalDir\config.example.json"
if (!(Test-Path $cfgFile) -and (Test-Path $cfgEx)) {
    Copy-Item $cfgEx $cfgFile
    Write-Host "-> Da khoi tao file config.json mau tai: $cfgFile (Hay dien thong tin cau hinh cua ban!)" -ForegroundColor Cyan
}

Write-Host "`n==================================================================" -ForegroundColor Green
Write-Host "🎉 CAI DAT SKILL TAO_VIDEOAI_FLOW v2.0 HOAN TAT 100%!             " -ForegroundColor Green
Write-Host "==================================================================" -ForegroundColor Green
Write-Host "`nSu dung ngay trong Antigravity bang lenh: /tao-videoai-flow" -ForegroundColor Cyan
