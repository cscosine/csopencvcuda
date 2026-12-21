# CUDA: NVCC (the version of its compiler), ROOT (its folder), from the recipe. The parts OpenCV is built with and needs.
if [ ! -x "$ROOT/bin/nvcc" ]; then
  echo "no $ROOT/bin/nvcc"
  exit 1
fi
found="$("$ROOT/bin/nvcc" --version | sed -n 's/.*, V\([0-9.]*\)$/\1/p')"
if [ "$found" != "$NVCC" ]; then
  echo "$ROOT has the compiler $found, not $NVCC"
  exit 1
fi
for file in include/cublas_v2.h include/cufft.h include/npp.h lib64/libcublas.so lib64/libcufft.so lib64/libnppc.so \
  lib64/libcudart_static.a lib64/stubs/libcuda.so; do
  if [ ! -e "$ROOT/$file" ]; then
    echo "no $ROOT/$file"
    exit 1
  fi
done
echo "$ROOT, compiler $found"
