# NVIDIA's apt repository for this Ubuntu, its key and its source as in NVIDIA's own instructions; left as it is when
# there is one already. Before cuda-install.sh and cudnn-install.sh.
ubuntu="$(. /etc/os-release && echo "${VERSION_ID/./}")"  # in a shell of its own: it sets VERSION, NAME...
repository="https://developer.download.nvidia.com/compute/cuda/repos/ubuntu$ubuntu/x86_64"
key=/usr/share/keyrings/cuda-archive-keyring.gpg
if ! grep -rqsF "$repository" /etc/apt/sources.list /etc/apt/sources.list.d; then
  download="$(mktemp -d)"
  curl -fsSL --retry 5 --retry-all-errors -o "$download/key.gpg" "$repository/cuda-archive-keyring.gpg"
  sudo install -m 644 "$download/key.gpg" "$key"
  rm -r "$download"
  echo "deb [signed-by=$key] $repository/ /" | sudo tee "/etc/apt/sources.list.d/cuda-ubuntu$ubuntu-x86_64.list"
fi
sudo apt-get -o Acquire::Retries=5 update

# Exact versions. Not --allow-downgrades: a newer one that something else on the machine needs is not replaced, apt says it.
install_packages() {
  sudo DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=5 install -y --no-install-recommends "$@"
}
