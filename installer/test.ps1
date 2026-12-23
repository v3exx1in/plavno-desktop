# Ставит Plavno, запускает, удаляет и проверяет, что осталось. Только для временной машины GitHub.
param([string]$Setup)
$ErrorActionPreference = 'Stop'
if (-not $env:GITHUB_ACTIONS) { throw 'Запускать только на машине GitHub' }
$app = "$env:LOCALAPPDATA\Programs\Plavno Desktop"
$data = "$env:APPDATA\Plavno Desktop"
$menu = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Plavno.lnk"
$desk = Join-Path ([Environment]::GetFolderPath('DesktopDirectory')) 'Plavno.lnk'
$key = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\{B0A6C1E4-7D52-4C0B-9E55-1F3A8D27C6B9}_is1'
$failed = @()
function Check($what, $ok) { "{0}: {1}" -f $(if ($ok) { 'да ' } else { 'НЕТ' }), $what | Out-Host; if (-not $ok) { $script:failed += $what } }
function Install { $p = Start-Process $Setup '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LANG=ru /TASKS=desktopicon' -PassThru -Wait; $p.ExitCode }

Check 'установка прошла' ((Install) -eq 0)
Check 'программа на месте' (Test-Path "$app\Plavno.exe")
Check 'Direct3D на месте' (Test-Path "$app\modules\x64\d3d\d3dcompiler_47.dll")
Check 'ярлык в меню Пуск' (Test-Path $menu)
Check 'ярлык на рабочем столе' (Test-Path $desk)
Check 'есть в списке программ Windows' (Test-Path $key)
$p = Start-Process "$app\Plavno.exe" -PassThru
Start-Sleep 20
Check 'запускается и работает 20 секунд' (-not $p.HasExited)
Check 'данные в своей папке' (Test-Path $data)
Check 'в папке программы нет данных' (-not (Test-Path "$app\tdata"))
$u = Start-Process "$app\unins000.exe" '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' -PassThru -Wait
Start-Sleep 5
Check 'удаление прошло' ($u.ExitCode -eq 0)
Check 'запущенная программа закрылась' ($p.HasExited)
Check 'файлы программы удалены' (-not (Test-Path "$app\Plavno.exe"))
Check 'ярлыки удалены' (-not (Test-Path $menu) -and -not (Test-Path $desk))
Check 'запись в списке программ удалена' (-not (Test-Path $key))
Check 'данные без вопроса не тронуты' (Test-Path $data)
Check 'повторная установка' ((Install) -eq 0)
if ($failed) { "::error title=Установщик::Не прошло: $($failed -join '; ')"; exit 1 }
"::notice title=Установщик::Все проверки прошли, файл {0:N1} МБ" -f ((Get-Item $Setup).Length / 1MB)
