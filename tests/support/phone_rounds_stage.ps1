# The phone and the PC played by a folder, for the loop freeing a phone (0729):
# put after the functions of mh.ps1 by tests/unit/test_launcher_phone_rounds.py.
# The phone: a folder Phone/DCIM/Camera; the PC: library holds a copy of a, b and c,
# another content under the name of d, nothing of e; f was set aside before.
$root = Join-Path ([IO.Path]::GetTempPath()) ([Guid]::NewGuid().ToString('N'))
$camera = Join-Path $root 'Phone/DCIM/Camera'
$library = Join-Path $root 'library'
$destination = Join-Path $root 'import'
$null = New-Item -ItemType Directory -Force -Path $camera, $library, $destination
foreach ($one in 'a', 'b', 'c', 'd', 'e', 'f') { [IO.File]::WriteAllText("$camera/$one.jpg", "photo $one") }
foreach ($one in 'a', 'b', 'c') { [IO.File]::WriteAllText("$library/$one.jpg", "photo $one") }
[IO.File]::WriteAllText("$library/d.jpg", 'photo D')
$said = [Collections.ArrayList]::new()
$pages = [Collections.ArrayList]::new()
$ran = [Collections.ArrayList]::new()
$plugged = $true
$locked = $false
$onMove = $null
function Write-Host { $null = $script:said.Add("$args") }
function Folder([string]$path) {
    $it = [pscustomobject]@{ Path = $path }
    $it | Add-Member ScriptMethod Items {
        if (-not $script:plugged) { throw 'unplugged' }
        if ($script:locked -and $this.Path.StartsWith((Join-Path $script:root 'Phone'))) { return @() }
        return @(Get-ChildItem -LiteralPath $this.Path | Sort-Object Name | ForEach-Object { Item $_ })
    }
    $it | Add-Member ScriptMethod CopyHere {
        param($item, $flags)
        if ($script:plugged) { Copy-Item -LiteralPath $item.Path -Destination $this.Path }
    }
    $it | Add-Member ScriptMethod MoveHere {
        param($item, $flags)
        if ($script:onMove) { & $script:onMove $item $this.Path; return }
        Move-Item -LiteralPath $item.Path -Destination $this.Path
    }
    return $it
}
function Item($file) {
    $it = [pscustomobject]@{ Path = $file.FullName; Name = $file.Name; IsFolder = [bool]$file.PSIsContainer; IsFileSystem = $false }
    $it | Add-Member ScriptProperty GetFolder { Folder $this.Path }
    $it | Add-Member ScriptMethod ExtendedProperty {
        param($name)
        if ($name -eq 'System.FileName') { return $this.Name }
        if ($name -eq 'System.Size') { return (Get-Item -LiteralPath $this.Path).Length }
        return $null
    }
    return $it
}
$shell = [pscustomobject]@{}
$shell | Add-Member ScriptMethod Namespace {
    param($which)
    if ($which -ne 17) { return Folder "$which" }
    $pc = [pscustomobject]@{}
    $pc | Add-Member ScriptMethod Items { if ($script:plugged) { return @(Item (Get-Item (Join-Path $script:root 'Phone'))) } else { return @() } }
    return $pc
}
# The container: the plan by name, the proof by content, the journal's `done`.
function _mh_phone_docker($lines, [string]$to, $page, $words) {
    $null = $script:ran.Add(((@($words) | Where-Object { "$_" -notmatch '[/\\]' }) -join ' ') + ' : ' + @($lines).Count)
    $out = @()
    if ($words[0] -eq 'phone-plan') {
        foreach ($line in $lines) {
            $name = Split-Path -Leaf ("$line" -split "`t")[0]
            if ($name -eq 'f.jpg') { $out += "set-aside`t$line`t20260101-120000`tpurged" }
            elseif (Test-Path "$script:library/$name") { $out += "library`t$line`t$name" }
            else { $out += "new`t$line" }
        }
    }
    if ($words[0] -eq 'phone-prove') {
        $staging = $words[[array]::IndexOf($words, '--staging') + 1]
        $proven = @()
        foreach ($line in $lines) {
            $fields = "$line" -split "`t"
            $hash = (Get-FileHash -LiteralPath (Join-Path $staging $fields[1])).Hash.ToLower()
            $held = @(Get-ChildItem $script:library | Where-Object { (Get-FileHash $_.FullName).Hash -eq $hash })
            if ($held -or $fields[0] -eq 'set-aside') { $proven += "proven`t$($fields[1])`t$($fields[2])`t$($fields[0])`t$hash`theld`t" }
            else { $out += "kept`t$($fields[1])`t$($fields[2])`tnot the same content" }
        }
        if ($proven) { $out = @("run`t20260301-120000") + $out + $proven }
    }
    return ,$out
}
# The page: what it was given, then its next answer (names to tick; `*`: what it ticks itself).
function _mh_phone_page($lines, $to, $name, $again, $run) {
    $shown = @($lines | ForEach-Object { Split-Path -Leaf ("$_" -split "`t")[1] })
    $null = $script:pages.Add("again=$again run=$run " + ($shown -join ','))
    $answer = $script:answers[0]
    $script:answers = @($script:answers | Select-Object -Skip 1)
    if ($answer -is [scriptblock]) { return (& $answer $lines) }
    $wanted = "$answer" -split ','
    return ,@($lines | Where-Object { $wanted -contains [IO.Path]::GetFileNameWithoutExtension(("$_" -split "`t")[1]) })
}
function _mh_phone_audit { $null = $script:said.Add('AUDIT') }
