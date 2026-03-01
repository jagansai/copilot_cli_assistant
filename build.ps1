# Build a standalone Windows executable with PyInstaller
# Output: dist\CopilotCLIAssistant.exe

param(
    [switch]$Console
)

$ErrorActionPreference = 'Stop'

# Ensure PyInstaller is available
if (-not (Get-Command pyinstaller -ErrorAction SilentlyContinue)) {
    Write-Host "Installing PyInstaller..." -ForegroundColor Cyan
    pip install pyinstaller
}

# PyInstaller needs the Tcl/Tk runtime files (DLLs + tcl folder) to be bundled
# so that tkinter can be imported when running the one-file exe. We try to
# detect the current Python install locations and add them automatically.

 $py = (Get-Command python -ErrorAction SilentlyContinue)
if (-not $py) {
    Write-Error "'python' not found in PATH. Install Python and retry."
    exit 1
}

$pythonPath = $py.Path

$pyCode = @'
import sys, os
base = sys.base_prefix
dll_dir = os.path.join(base, 'DLLs')
paths = []
if os.path.isdir(dll_dir):
    for f in os.listdir(dll_dir):
        if f.lower().startswith(('tcl', 'tk')) and f.lower().endswith(('.dll', '.pyd')):
            paths.append(os.path.join(dll_dir, f))
# Add the tcl folder (contains tcl/tk scripts)
tcl_dir = os.path.join(base, 'tcl')
if os.path.isdir(tcl_dir):
    paths.append(tcl_dir)
print('\n'.join(paths))
'@

$pyOut = & $pythonPath -c $pyCode

# Verify the selected Python can import tkinter. If not, abort to avoid building a broken exe.
try {
    & $pythonPath -c "import tkinter" 2>$null
    $tkok = $LASTEXITCODE -eq 0
} catch {
    $tkok = $false
}
if (-not $tkok) {
    Write-Host "The Python interpreter at $pythonPath cannot import tkinter.\nPlease run this script with a Python that has Tkinter available (typically the system Python distribution), or install Tcl/Tk for this interpreter." -ForegroundColor Red
    exit 1
}

$addBinaryArgs = @()
$addDataArgs = @()
if ($pyOut) {
    $lines = $pyOut -split "\n" | Where-Object { $_ -ne '' }
    foreach ($item in $lines) {
        if (Test-Path $item -PathType Leaf) {
            # DLL file -> record path to add as binary into root
            $addBinaryArgs += $item
        } elseif (Test-Path $item -PathType Container) {
            # folder (tcl) -> record for add-data under 'tcl'
            $addDataArgs += $item
        }
    }
}

# Build the argument list for PyInstaller so PowerShell passes each token correctly
$pyinstallerArgs = @(
    '--onefile',
    '--name', 'CopilotCLIAssistant',
    '--hidden-import', 'tkinter',
    '--hidden-import', '_tkinter',
    '--collect-all', 'tkinter'
)

if ($Console) {
    $pyinstallerArgs += '--console'
} else {
    $pyinstallerArgs += '--windowed'
}

foreach ($item in $addBinaryArgs) {
    # Append each binary as two tokens: the option and the SRC;DEST value
    $pyinstallerArgs += '--add-binary'
    $pyinstallerArgs += ("{0};." -f $item)
}

# (debug output removed)

# If you want to include the tcl folder add-data, uncomment handling below and the lines that populate $addDataArgs
# foreach ($arg in $addDataArgs) {
#     if ($arg -match '^(--add-data)\s+"?(.*)"?$') {
#         $pyinstallerArgs += $matches[1]
#         $pyinstallerArgs += $matches[2]
#     } else {
#         $pyinstallerArgs += $arg
#     }
# }

$pyinstallerArgs += 'main.py'

# Ensure PyInstaller is installed into the selected Python environment
& $pythonPath -m PyInstaller --version > $null 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "PyInstaller not found in $pythonPath. Installing into that interpreter..." -ForegroundColor Yellow
    & $pythonPath -m pip install --upgrade pip
    & $pythonPath -m pip install pyinstaller
}

foreach ($item in $addDataArgs) {
    $pyinstallerArgs += '--add-data'
    $pyinstallerArgs += ("{0};tcl" -f $item)
}
Write-Host "Running: $pythonPath -m PyInstaller $($pyinstallerArgs -join ' ')" -ForegroundColor Cyan
& $pythonPath -m PyInstaller @pyinstallerArgs

Write-Host "`nBuild complete: dist\CopilotCLIAssistant.exe" -ForegroundColor Green
