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
package, `opencv`. The recipe, [`csopencvcuda_project.py`](csopencvcuda_project.py), is written with csorchestrator;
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

`csorchestrator --recipe csopencvcuda_project.py run -p configure --compiler gcc`: OpenCV's summary says the version of CUDA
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

### Why these options

The options of OpenCV are in the fork's `csCMakeProjectSetup.json`; the rest is in the recipe. The choices and their reasons:

| Choice | Why |
|---|---|
| The modules of opencv_contrib, `OPENCV_ENABLE_NONFREE` off | The extra modules without the algorithms OpenCV itself marks as not free to use |
| No Python, no Java | A package for C++ projects: their builds would need numpy, a JDK, and an archive for each Python |
| No tests, performance tests, examples, applications | Not part of what a consumer links; the build is hours long already |
| Shared libraries | An application ships only the modules it links |
| `CMAKE_INSTALL_RPATH` = `$ORIGIN`, without the folders of the build | The libraries find each other wherever the archive is unpacked |
| Debug and Release | The other configurations of the csCMake projects link one of these two |
| TBB on | The threads of the parallel loops; on Ubuntu the system's TBB |
| No pkg-config files | The consumers use the CMake package |
| Linux x64: `-march=x86-64`, from csCMake's generic presets | A processor with SSE3, OpenCV's own baseline, is enough. OpenCV still builds its AVX, AVX2 and AVX-512 code apart and chooses it at run time |
| Windows: the folders of MinGW, MSYS2, Strawberry Perl and Git ignored, no assembler | A runner has them all on the `PATH`, and CMake would take their libraries, which are MinGW's; OpenCV's check of the assembler would take MinGW's too |
| Two lists of Ubuntu packages | The `-dev` ones build OpenCV; what the libraries load is all a consumer needs |
| `libunwind-dev` on Ubuntu 22.04 | GStreamer's `-dev` package needs it; named, so that apt takes it in place of the `libunwind-14-dev` of the runner's image |
| Ubuntu: Ninja, one configuration at a time | OpenCV compiles its kernels with `FindCUDA`, older than Ninja Multi-Config |
| Windows: MSVC only | OpenCV compiles CUDA there with MSVC only |
| OpenCV's `FindCUDA`, not CMake's | CMake's forgets `CUDA_CUDA_LIBRARY` when `CUDA_TOOLKIT_ROOT_DIR` is given |
| `CUDA_CUDA_LIBRARY` is the stub of the toolkit (Ubuntu) | The real `libcuda` comes with the driver, which a runner without a GPU does not have |
| `CUDA_ARCH_BIN` 75, 86, 87, 89 (Windows: 75, 86, 87), no PTX | Turing (RTX 20), Ampere (RTX 30), Jetson Orin, Ada (RTX 40): code compiled for each. Without PTX, a GPU of another architecture is not supported |
| `OPENCV_ALLOCATOR_STATS_COUNTER_TYPE` = `int64_t` (Windows) | A 64-bit counter of the memory allocated |
| CUDA and cuDNN at an exact version | A consumer's CMake looks for the same one |
| Windows: Media Foundation as a videoio plugin, Orbbec cameras off | `opencv_videoio` does not need Media Foundation, which Windows Server Core and the N editions do not have: a program using it starts there; it reads videos through FFmpeg, except on Server Core, which lacks the Video for Windows FFmpeg needs (Motion JPEG only) |

What the forks change in the sources: opencv's `cscosine/README.md`, one line for each commit.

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

In the recipe of the project, with csorchestrator:

```python
cv = p.provider("csopencvcuda", version="5.1.0-cuda.1")
p.repo("myLibrary", ref="main").build(...).depends_on(cv["opencv"])
```

`find_package(OpenCV)` looks for that CUDA, with the `FindCUDA` installed with OpenCV. On Ubuntu the libraries OpenCV loads
(`RUNTIME_PACKAGES`, `RUNTIME_PACKAGES_OF`) come with it, as for csopencvcpu. csopencvcpu and csopencvcuda have a package of
the same name: a project takes one.

Video on Windows: OpenCV reads videos through plugins it loads at run time from the folder of `opencv_videoio` (the
prebuilt FFmpeg, Media Foundation); nothing links them, so a deployment ships them by name. `OpenCVConfig.cmake` lists
them in `OpenCV_VIDEOIO_PLUGINS` (empty on Linux, where the backends are built in):

```cmake
cs_find_package(myApp PRIVATE OpenCV REQUIRED CONFIG)
cs_deployment(app TARGETS myApp)
if(OpenCV_VIDEOIO_PLUGINS)
  cs_deployment(app PLUGINS ${OpenCV_VIDEOIO_PLUGINS} DESTINATION ${CMAKE_INSTALL_BINDIR})
endif()
```

---

## License

The scripts of this repository are licensed under the [MIT License](LICENSE). OpenCV keeps its own (Apache-2.0). CUDA and
cuDNN are NVIDIA's, under its license: not in the packages, installed from NVIDIA's servers.
