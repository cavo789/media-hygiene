# One session of the loop on that stage, then what was said, shown and left (0729).
$device = @{ item = (Item (Get-Item (Join-Path $root 'Phone'))); dcim = (Item (Get-Item (Join-Path $root 'Phone/DCIM'))); only = '' }
$list = _mh_phone_list $shell $device.item $device.dcim ''
$plan = _mh_phone_docker $list.Lines $destination @() @('phone-plan')
$global:LASTEXITCODE = 0
_mh_phone_clear $shell $device $list.Items $plan $null $destination
$plugged = $true
$locked = $false
@{ said = @($said); pages = @($pages); ran = @($ran); code = $global:LASTEXITCODE
   phone = @(Get-ChildItem $camera | ForEach-Object { $_.BaseName })
   pc = @(Get-ChildItem $destination -Recurse -Force -File | ForEach-Object { $_.Name })
   folders = @(Get-ChildItem $destination -Force -Directory | ForEach-Object { $_.Name })
} | ConvertTo-Json
