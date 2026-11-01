# ==============================================================================
# BỘ CÀI ĐẶT TỰ ĐỘNG SKILL TAO_VIDEOAI_FLOW CHO GOOGLE ANTIGRAVITY
# ==============================================================================

Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host "   CAI DAT SKILL: TAO_VIDEOAI_FLOW CHO GOOGLE ANTIGRAVITY        " -ForegroundColor Cyan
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
if ($LASTEXITCODE -ne 0) {
    Write-Host "[CANH BAO] Cai dat requirements gap su co. Vui long kiem tra lai pip." -ForegroundColor Yellow
}

# 3. Cai dat Playwright Browser
Write-Host "`n[3/4] Khoi tao trinh duyet tu dong Playwright..." -ForegroundColor Yellow
playwright install chromium

# 4. Dang ky vao Antigravity Skills Global Config
Write-Host "`n[4/4] Dang ky Skill vao thu muc Antigravity Global..." -ForegroundColor Yellow
$targetGlobalDir = "$HOME\.gemini\config\skills\tao-videoai-flow"

if ($PSScriptRoot -ne $targetGlobalDir) {
    if (!(Test-Path $targetGlobalDir)) {
        New-Item -ItemType Directory -Path $targetGlobalDir -Force | Out-Null
    }
    Copy-Item -Path "$PSScriptRoot\*" -Destination $targetGlobalDir -Recurse -Force
    Write-Host "-> Da sao chep skill vao: $targetGlobalDir" -ForegroundColor Green
} else {
    Write-Host "-> Skill da nam san tai: $targetGlobalDir" -ForegroundColor Green
}

# Khoi tao file config.json neu chua co
$cfgFile = "$targetGlobalDir\config.json"
$cfgEx = "$targetGlobalDir\config.example.json"
if (!(Test-Path $cfgFile) -and (Test-Path $cfgEx)) {
    Copy-Item $cfgEx $cfgFile
    Write-Host "-> Da khoi tao file config.json mau tai: $cfgFile" -ForegroundColor Cyan
}

Write-Host "`n==================================================================" -ForegroundColor Green
Write-Host "🎉 CHUC MUNG! CAI DAT SKILL TAO_VIDEOAI_FLOW THANH CONG!        " -ForegroundColor Green
Write-Host "==================================================================" -ForegroundColor Green
Write-Host "`nCach su dung trong Antigravity:" -ForegroundColor White
Write-Host "1. Mo Google Antigravity tren may tinh cua ban." -ForegroundColor Yellow
Write-Host "2. Go truc tiep prompt yeu cau, vi du:" -ForegroundColor Yellow
Write-Host "   'Dung skill Tao_VideoAI_Flow tao video tu anh va noi dung sau...'" -ForegroundColor Cyan
Write-Host "3. Hoac dung lenh: /tao-videoai-flow" -ForegroundColor Cyan
Write-Host "`nChi tiet huong dan xem tai file README.md." -ForegroundColor Gray
