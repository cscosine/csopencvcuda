# cuDNN: PACKAGES_VERSION from the recipe.
found="$(dpkg-query -W -f '${db:Status-Status} ${Version}' libcudnn9-dev-cuda-13 2>/dev/null || true)"
case "$found" in
  "installed $PACKAGES_VERSION") echo "libcudnn9-dev-cuda-13 $PACKAGES_VERSION" ;;
  "installed "*) echo "libcudnn9-dev-cuda-13 is ${found#installed }, not $PACKAGES_VERSION"; exit 1 ;;
  *) echo "no package libcudnn9-dev-cuda-13"; exit 1 ;;
esac
