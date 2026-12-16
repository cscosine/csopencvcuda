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

csorchestrator, with its GUI and TUI: `setup.sh` installs the pinned version (v1.0.0-rc1). Another one:
`./setup.sh --csorchestrator=<tag or branch>`; a local clone, editable: `./setup.sh --csorchestrator=../csorchestrator`
(Windows: `.\setup.ps1 -CsOrchestrator <...>`).

The recipe, `csopencvcuda_project.py`, says what is built and released. It runs here, and the GitHub workflow is
generated from it (a pre-commit hook does it at every commit):

```bash
csorchestrator --recipe csopencvcuda_project.py describe         # its steps and profiles
csorchestrator --recipe csopencvcuda_project.py run              # the variants of this machine (--variant gcc: one compiler)
csorchestrator --recipe csopencvcuda_project.py gui              # the same from a window (tui: in the terminal)
csorchestrator --recipe csopencvcuda_project.py generate github  # the workflow, after a change of the recipe
```

In VS Code, "Tasks: Run Task": check out everything, check out and build, build, open the GUI.

Generated files, never edited by hand:

| Path | Made by | |
|---|---|---|
| `.github/workflows/csopencvcuda.yml` | `generate github` | Edit the recipe, then regenerate |
| `.github/workflows/csopencvcuda-retry.yml` | the same command | Runs again the jobs GitHub had no runner for |
| `_csw/` *(git-ignored)* | a local run | Sources, builds, installs, releases; `csorchestrator --recipe csopencvcuda_project.py clean all` deletes it |

Checks and tests:

```bash
pre-commit run --all-files
pytest                        # --run-all: every test, as CI; --run=<marker>: an opt-in group (tests/conftest.py)
```

The shared files (setup, checks, CI, agent rules) come from
[cs-project-template](https://github.com/cscosine/cs-project-template); to bring them to its latest version, on a
branch: `copier update --defaults`.

## Working in VS Code

`./open-code.sh [filter]` (Windows: `.\open-code.ps1 [filter]`) opens VS Code with the venv active. When the project has
C++ sources of its own (a `CMakeLists.txt` and a `csCMakeProjectSetup.json`), it attaches the window to one of their
builds, made by a local run of the recipe (`csorchestrator --recipe csopencvcuda_project.py run`); before the first build it opens a
Python-only window. Without C++ sources it opens the folder.
The filter is a part of the build folder name or of the compiler (`gcc`, `clang`, `msvc`, `clang-cl`),
needed when there are several builds.

The script writes a **workspace file** for the chosen build, `<build>/csopencvcuda.code-workspace`, and opens it
(not the folder): it holds the build's settings (build folder, configurations, IntelliSense, debugger). The window title
shows `csopencvcuda - <build>`. To come back: run the script again, or File > Open Recent and pick that
workspace. Opening the folder itself (`code .`) gives a window without the build: CMake Tools would ask for a kit and
configure a new build of its own. Each build has its own workspace file and window, so gcc and clang can be open side
by side. The builds are found from the csCMake layout of `csCMakeProjectSetup.json`; CMake is the one that made the
build (its path is in the build's `CMakeCache.txt`).

Needs VS Code with its `code` command on the PATH (the Linux packages and the Windows installer add it; otherwise the
script says which file to open by hand) and, on Linux, gdb to debug.

The first time in a window (VS Code remembers it):

1. CMake Tools asks "Select a kit": pick **`[Unspecified]`**, the build keeps its own compiler. CMake Tools then
   configures (Output, CMake).
2. Linux: clangd asks to install itself, or to disable the other IntelliSense: yes. Windows (Visual Studio builds):
   nothing to do, IntelliSense comes from CMake Tools.

Every day:

- The configuration (those of the build) and Build (F7): the status bar.
- Tests: the Testing view (Catch2: one entry per test case), run or debug one.
- The launch target (status bar): Run and Debug, "Debug the launch target" (F5, it builds first); with Catch2 also
  "Debug the launch target (Catch2 test spec)" (a test name or a `[tag]`).
- Install (for the next libraries, the deployments): command palette, "CMake: Install".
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
