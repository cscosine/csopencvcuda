# csopencvcuda

OpenCV 5 with CUDA and cuDNN, for Linux and Windows x64, as a binary package, built with
[csorchestrator](https://github.com/cscosine/csorchestrator). Without a GPU:
[csopencvcpu](https://github.com/cscosine/csopencvcpu).

<!-- cs-template:begin (this block is owned by cs-project-template: do not edit; the rest of the file is the project's) -->
## Getting started

Requires Python 3.11 or newer, Git and [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
./setup.sh                    # Windows: .\setup.ps1
source .venv/bin/activate     # Windows: .\.venv\Scripts\Activate.ps1
```

`setup.sh` creates `.venv`, installs the project with its development tools and csorchestrator, and installs the
pre-commit hooks. It installs with uv, which is faster than pip and keeps each package once on the disk for all the
projects. Without uv: `./setup.sh --pip` (Windows: `.\setup.ps1 -Pip`).

Another csorchestrator than the pinned one: `./setup.sh --csorchestrator=<tag, branch or folder of a local clone>`
(Windows: `.\setup.ps1 -CsOrchestrator <...>`).

The recipe, `csopencvcuda_project.py`, says what is built and released. The GitHub workflow is generated from it, by a
pre-commit hook at every commit.

```bash
csorchestrator run            # builds it here
csorchestrator gui            # the same from a window
```

For everything else (part of a build, work on a library, change the recipe, make a release) refer to the csorchestrator
[documentation](https://cscosine.github.io/csorchestrator/) and [README](https://github.com/cscosine/csorchestrator#readme).

Checks and tests:

```bash
pre-commit run --all-files
pytest                        # --run-all: every test, as CI; --run=<marker>: an opt-in group (tests/conftest.py)
```

The shared files (setup, checks, CI, agent rules) come from
[cs-project-template](https://github.com/cscosine/cs-project-template); to bring them to its latest version, on a
branch: `copier update --defaults`.

## Working in VS Code

```bash
./open-code.sh [filter]       # Windows: .\open-code.ps1 [filter]
```

It opens VS Code on a build made by `csorchestrator run`; the filter, a part of its name (`gcc`),
chooses among several. For the first time in a window, the tests and the debugger refer to
[Working in VS Code](https://github.com/cscosine/cs-project-template/blob/main/docs/vscode.md).
<!-- cs-template:end -->

## Overview

**csopencvcuda** builds OpenCV 5 with the modules of opencv_contrib, with CUDA and cuDNN, and releases it as a binary
package, `opencv`. The recipe, [`csopencvcuda_project.py`](csopencvcuda_project.py), is written with csorchestrator 1.0;
the GitHub workflow ([`.github/workflows/csopencvcuda.yml`](.github/workflows/csopencvcuda.yml)) is generated from it.

> [!IMPORTANT]
> Do not build OpenCV on your machine (`csorchestrator --recipe csopencvcuda_project.py run`): it takes hours and a lot of
> disk. The tests (`pytest`), the generation of the workflow and a configure alone (below) are enough to check a change;
> the builds run on GitHub.

### Configure alone

A profile of this machine, in `cs-workspace.local.toml` (not committed), stops before the build:

```toml
[profiles.configure]
description = "what the system has, the checkouts, eigen3, and OpenCV configured"
select = [
  { step = "system" },
  { tag = "checkout" },
  { step = "provide" },
  { step = "build/opencv", actions = ["configure"] },
]
```

`csorchestrator --recipe csopencvcuda_project.py run -p configure --variant gcc`: OpenCV's summary says the version of CUDA
and cuDNN it found.

---

## CUDA and cuDNN

| | Version | Ubuntu | Windows |
|---|---|---|---|
| CUDA | 13.3.1 | NVIDIA's apt repository, `/usr/local/cuda-13.3` | NVIDIA's archives, `C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v13.3` |
| cuDNN (for CUDA 13) | 9.24.0 | NVIDIA's apt repository | NVIDIA's archive, `C:/Program Files/NVIDIA/CUDNN/v9.24.0-cuda13` |

The recipe has them as software of the system, with the scripts of [`nvidia/`](nvidia): a check, which says if that very
version is there, and an install. They are in the manifest of the release, so the projects that take `opencv` check and
install the same.

- **On GitHub**: installed when missing, tried again when a download fails.
- **On your machine**: only checked. What is missing is said with the command that installs it, to run yourself: it needs
  `sudo` (on Windows, a terminal opened as administrator).

Only the parts OpenCV uses are installed: the compiler, cuBLAS, cuFFT, NPP and cuDNN; about 2 GB of downloads, instead of
6 (Linux) and 4.5 (Windows) for NVIDIA's whole packages. A toolkit installed in another way is as good, when it has that
version. On Windows NVIDIA's installers are not used: the one of cuDNN fails on GitHub's runner of Visual Studio 2026.

A new version: the constants at the top of the recipe, and the folders in the presets of the fork of opencv
(`csCMakeProjectSetup.json`).

---

## Architecture & Build Pipeline

### Sources

The cscosine forks [opencv](https://github.com/cscosine/opencv) and
[opencv_contrib](https://github.com/cscosine/opencv_contrib), same layout and same tags: the upstream release, the commits
common to the CPU and the CUDA builds, then the CUDA setup (opencv's `cscosine/README.md`). What is built and how (modules,
options, the GPU architectures, csCMake presets) is in the fork of opencv, `csCMakeProjectSetup.json`. opencv_contrib has no
build of its own: opencv's reads its sources.

### Version

`OPENCV` in [`csopencvcuda_project.py`](csopencvcuda_project.py) is the version of OpenCV (the same in
[`pyproject.toml`](pyproject.toml)) and of the package `opencv`; `VERSION` is the release's, `<OpenCV>-cuda.<n>`, with `n`
our build level: a rebuild of the same OpenCV (a change of the forks, another CUDA, new providers) is the next `n`. The two
forks are tagged `v<VERSION>` too, on the commits built.

Pushing the tag `v<VERSION>-rc1` builds every variant and publishes a pre-release; `v<VERSION>`, on the same commit, builds
nothing and publishes the files of the last candidate as the final release.

### Build matrix

| OS | Architecture | Compiler | Generator |
|---|---|---|---|
| Ubuntu 22.04, 24.04 | `x64` | GCC, Clang | Ninja |
| Windows 10 | `x64` | MSVC | Visual Studio 2022 |

A consumer with another generator or compiler of the same system takes the most compatible one. GitHub's runners have no
GPU: the builds are compiled there, not run on CUDA.

---

## Consuming csopencvcuda

In the recipe of the project, with csorchestrator 1.0:

```python
cv = p.provider("csopencvcuda", version="5.1.0-cuda.4")
p.repo("myLibrary", ref="main").build(...).depends_on(cv["opencv"])
```

`find_package(OpenCV)` looks for that CUDA, with the `FindCUDA` installed with OpenCV. On Ubuntu the libraries OpenCV loads
(`RUNTIME_PACKAGES`, `RUNTIME_PACKAGES_OF`) come with it, as for csopencvcpu. csopencvcpu and csopencvcuda have a package of
the same name: a project takes one.

---

## License

The scripts of this repository are licensed under the [MIT License](LICENSE). OpenCV keeps its own (Apache-2.0). CUDA and
cuDNN are NVIDIA's, under its license: not in the packages, installed from NVIDIA's servers.
