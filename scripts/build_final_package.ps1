param(
    [string]$OutputZip = "C:\Users\MEZARC1\Desktop\network-intrusion-detection-ai-final-package.zip",
    [string]$OutputBundle = "C:\Users\MEZARC1\Desktop\network-intrusion-detection-ai.git.bundle"
)

$ErrorActionPreference = "Stop"

$projectRoot = Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")
$stageRoot = "C:\tmp\network-intrusion-detection-ai-final-stage"
$stageProject = Join-Path $stageRoot "network-intrusion-detection-ai"

Push-Location $projectRoot
try {
    git bundle create $OutputBundle --all

    if (Test-Path -LiteralPath $stageRoot) {
        Remove-Item -LiteralPath $stageRoot -Recurse -Force
    }
    New-Item -ItemType Directory -Force -Path $stageProject | Out-Null

    foreach ($item in @(".gitignore", "README.md", "requirements.txt", "streamlit_app.py")) {
        Copy-Item -LiteralPath (Join-Path $projectRoot $item) -Destination $stageProject -Force
    }

    foreach ($dir in @("src", "api", "scripts", "notebooks", "docs", "models", "outputs")) {
        Copy-Item -LiteralPath (Join-Path $projectRoot $dir) -Destination (Join-Path $stageProject $dir) -Recurse -Force
    }

    Get-ChildItem -Recurse -Directory -Filter "__pycache__" -LiteralPath $stageProject |
        Remove-Item -Recurse -Force

    New-Item -ItemType Directory -Force -Path (Join-Path $stageProject "data") | Out-Null
    Copy-Item -LiteralPath (Join-Path $projectRoot "data\processed") -Destination (Join-Path $stageProject "data\processed") -Recurse -Force
    New-Item -ItemType Directory -Force -Path (Join-Path $stageProject "data\raw") | Out-Null
    Copy-Item -LiteralPath (Join-Path $projectRoot "data\raw\.gitkeep") -Destination (Join-Path $stageProject "data\raw\.gitkeep") -Force

    Copy-Item -LiteralPath $OutputBundle -Destination (Join-Path $stageRoot "network-intrusion-detection-ai.git.bundle") -Force

    if (Test-Path -LiteralPath $OutputZip) {
        Remove-Item -LiteralPath $OutputZip -Force
    }
    Compress-Archive -Path @($stageProject, (Join-Path $stageRoot "network-intrusion-detection-ai.git.bundle")) -DestinationPath $OutputZip -Force

    Write-Output "Final zip: $OutputZip"
    Write-Output "Git bundle: $OutputBundle"
}
finally {
    Pop-Location
}

