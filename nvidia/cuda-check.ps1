# CUDA: $Nvcc (the version of its compiler), $Root (its folder), from the recipe. The parts OpenCV is built with and needs.
if (!(Test-Path "$Root/bin/nvcc.exe")) { Write-Output "no $Root/bin/nvcc.exe"; exit 1 }
$found = if ((& "$Root/bin/nvcc.exe" --version | Out-String) -match ', V([0-9.]+)') { $Matches[1] } else { 'unknown' }
if ($found -ne $Nvcc) { Write-Output "$Root has the compiler $found, not $Nvcc"; exit 1 }
foreach ($file in 'nvvm/bin/cicc.exe', 'include/cublas_v2.h', 'include/cufft.h', 'include/npp.h', 'lib/x64/cuda.lib',
  'lib/x64/cublas.lib', 'lib/x64/cudart_static.lib', 'lib/x64/cufft.lib', 'lib/x64/nppc.lib') {
  if (!(Test-Path "$Root/$file")) { Write-Output "no $Root/$file"; exit 1 }
}
Write-Output "$Root, compiler $found"
