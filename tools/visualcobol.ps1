# Socle : construction et tests avec Visual COBOL, sous Windows.
#   powershell -ExecutionPolicy Bypass -File tools\visualcobol.ps1
# Meme source et memes tests qu'avec GnuCOBOL (Makefile). Un avertissement,
# un test en echec ou une reponse differente du calcul de reference rend 1.
$ErrorActionPreference = 'Stop'
$racine = Split-Path $PSScriptRoot
$sortie = Join-Path $racine 'build\vc'
$vc = $env:VISUAL_COBOL
if (-not $vc) { $vc = 'C:\Program Files (x86)\Rocket Software\Visual COBOL' }
if (-not (Test-Path "$vc\CreateEnv.bat")) { Write-Output "Visual COBOL introuvable : $vc"; exit 1 }
if (Test-Path $sortie) { Remove-Item $sortie -Recurse -Force }
New-Item -ItemType Directory -Force $sortie | Out-Null

$modules = @(Get-ChildItem "$racine\src\cobol\*.cbl")
$tests = @(Get-ChildItem "$racine\tests\cobol\*.cbl")
# Programmes principaux : compiles pour controle, lies par tools\acces.py.
$principaux = @(Get-ChildItem "$racine\src\batch\*.cbl")
$objets = ($modules | ForEach-Object { "$($_.BaseName).obj" }) -join ' '
$lignes = @('@echo off', "call `"$vc\CreateEnv.bat`" >nul 2>&1",
    "set PATH=$vc\bin64;%PATH%", "set LIB=$vc\lib64;%LIB%",
    "set COBCPY=$racine\src\copy", "cd /d `"$sortie`"")
# NOOUTDD : sinon DISPLAY ecrit dans un fichier SYSOUT, comme sur z/OS.
# INDD : ACCEPT lit le fichier SYSIN, comme sur z/OS, lignes de 200.
foreach ($f in $modules + $tests + $principaux) {
    $n = $f.BaseName
    $lignes += "cobol `"$($f.FullName)`",$n.obj,$n.lst,nul DIALECT(ENTCOBOL) CHARSET(ASCII) CHECKNUM WARNINGS(3) NOOUTDD INDD(SYSIN 200 L) NOQUERY; >$n.log 2>&1"
    $lignes += "if errorlevel 1 (echo ECHEC $n & type $n.log & exit /b 1)"
}
foreach ($f in $tests) {
    $n = $f.BaseName
    $lignes += "cbllink -o$n.exe $n.obj $objets >$n.lien 2>&1"
    $lignes += "if not exist $n.exe (echo ECHEC lien $n & type $n.lien & exit /b 1)"
}
foreach ($f in $tests | Where-Object { $_.BaseName -like 'UT*' }) {
    $n = $f.BaseName
    $lignes += ".\$n.exe >$n.txt 2>&1"
    $lignes += "echo %errorlevel% >$n.rc"
}
# Les tests Python appellent les pilotes compiles ici. test_tracabilite.py
# controle un outil, pas les programmes : il reste a make ci.
$lignes += "set PILOTE_DOSSIER=$sortie", "cd /d `"$racine`"", 'python -m pytest -q tests/python --ignore=tests/python/test_tracabilite.py', "echo %errorlevel% >`"$sortie\pytest.rc`""
$lignes += 'exit /b 0'
[IO.File]::WriteAllLines("$sortie\construire.bat", [string[]]$lignes, [Text.Encoding]::Default)
cmd /c "`"$sortie\construire.bat`""
if ($LASTEXITCODE -ne 0) { exit 1 }

$echec = $false
foreach ($f in $modules + $tests + $principaux) {
    $alertes = @(Get-Content "$sortie\$($f.BaseName).log" | Where-Object { $_ -match 'COBCH\d+' })
    if ($alertes) { $echec = $true; $alertes }
}
foreach ($f in $tests | Where-Object { $_.BaseName -like 'UT*' }) {
    $n = $f.BaseName
    $texte = @(Get-Content "$sortie\$n.txt")
    $code = "$(Get-Content "$sortie\$n.rc")".Trim()
    $bilan = @($texte | Where-Object { $_ -match '^BILAN : \d+ REUSSI\(S\), 0000 ECHEC' })
    if ($code -ne '0' -or $bilan.Count -ne 1) { $echec = $true; "$n : code $code"; $texte | Where-Object { $_ -notmatch '^REUSSI' } }
    else { "$n : $bilan" }
}
if ("$(Get-Content "$sortie\pytest.rc")".Trim() -ne '0') { $echec = $true }
if ($echec) { Write-Output 'Visual COBOL : ECHEC'; exit 1 }
Write-Output 'Visual COBOL : tout est conforme'
exit 0