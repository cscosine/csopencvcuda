# cuDNN: $Version (major.minor.patch), $Root (its folder), from the recipe.
if (!(Test-Path "$Root/include/cudnn_version.h")) { Write-Output "no $Root/include/cudnn_version.h"; exit 1 }
$header = Get-Content "$Root/include/cudnn_version.h" -Raw
$found = ('MAJOR', 'MINOR', 'PATCHLEVEL' | ForEach-Object {
  if ($header -match "#define CUDNN_$_\s+(\d+)") { $Matches[1] } else { '?' }
}) -join '.'
if ($found -ne $Version) { Write-Output "$Root has cuDNN $found, not $Version"; exit 1 }
foreach ($file in 'bin/x64/cudnn64_9.dll', 'lib/x64/cudnn.lib') {
  if (!(Test-Path "$Root/$file")) { Write-Output "no $Root/$file"; exit 1 }
}
Write-Output "$Root, cuDNN $found"
