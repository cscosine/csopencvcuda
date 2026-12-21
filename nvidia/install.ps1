# NVIDIA's archives unpacked in one folder, without its installer (the one of cuDNN fails on GitHub's Visual Studio 2026
# runner). From the recipe: $Root (the folder), $Archives (each with its Url and Sha256), $Folders (those of its programs
# and DLLs), $Variable (an environment variable for $Root, or ''). As administrator: $Root is in Program Files.
$system = "$env:SystemRoot/System32"  # its curl and tar, not those of Git
$downloads = Join-Path ([IO.Path]::GetTempPath()) 'csopencvcuda'
New-Item -ItemType Directory -Force $downloads, $Root | Out-Null
foreach ($archive in $Archives) {
  $file = Join-Path $downloads ($archive.Url -split '/')[-1]
  if (!(Test-Path $file) -or (Get-FileHash $file -Algorithm SHA256).Hash -ne $archive.Sha256) {
    Write-Output "Downloading $($archive.Url)"
    & "$system/curl.exe" -fsSL --retry 5 --retry-all-errors -o $file $archive.Url
    if ($LASTEXITCODE -ne 0) { throw "curl ended with ${LASTEXITCODE}: $($archive.Url)" }
    $found = (Get-FileHash $file -Algorithm SHA256).Hash
    if ($found -ne $archive.Sha256) { Remove-Item $file; throw "not the file expected (sha256 $found): $($archive.Url)" }
  }
  Write-Output "Unpacking $(Split-Path $file -Leaf)"
  & "$system/tar.exe" -xf $file -C $Root --strip-components=1
  if ($LASTEXITCODE -ne 0) { throw "tar ended with ${LASTEXITCODE}: $file" }
  Remove-Item $file
}

# For the programs that use it: the next steps of a job; on a machine, its user decides.
$paths = $Folders | ForEach-Object { (Join-Path $Root $_) -replace '/', '\' }
if ($env:GITHUB_PATH) {
  $paths | Out-File $env:GITHUB_PATH -Append -Encoding utf8
  if ($Variable) { "$Variable=$Root" | Out-File $env:GITHUB_ENV -Append -Encoding utf8 }
} else {
  Write-Output "Installed in $Root. The programs that use it need in the PATH: $($paths -join ';')"
  if ($Variable) { Write-Output "Some look for it in the environment variable $Variable=$Root" }
}
