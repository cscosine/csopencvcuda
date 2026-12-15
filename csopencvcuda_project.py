#!/usr/bin/env python3
"""OpenCV 5 with CUDA and cuDNN (and opencv_contrib) on csorchestrator 1.0, for Linux and Windows x64, built against the
eigen3 of third_party_base_libs, released as the package ``opencv``. CUDA and cuDNN are of the system: the scripts in
``nvidia/`` look for them and install them, for this project's builds and for those of its consumers.

    csorchestrator --recipe csopencvcuda_project.py describe
    csorchestrator --recipe csopencvcuda_project.py generate github
"""

from collections.abc import Mapping
from pathlib import Path

from csorchestrator.api.project import Project, standard_profiles
from csorchestrator.api.recipe import Recipe
from csorchestrator.backends.github_workflow import FromGit, Triggers
from csorchestrator.domain.package import Use
from csorchestrator.domain.platform import Architecture, Compiler, Generator, Host, OsVersion
from csorchestrator.domain.system import On, Scripts, SystemSoftware
from csorchestrator.toolbox import cscmake
from csorchestrator.toolbox.cscmake import DEBUG, RELEASE, CsCMake

GIT = "https://github.com/cscosine"
OPENCV = "5.1.0"
VERSION = f"{OPENCV}-cuda.4"
"""Of the release: OpenCV's, then our build level. Its tags, on one commit: ``v<VERSION>-rc1`` builds and publishes a
candidate, ``v<VERSION>`` publishes the last one as the final."""
CSCMAKE_REF = "v1.4.0-rc3"
"""The first csCMake with csCMake in ``<workspace>/src/csCMake`` (its ``src`` layouts)."""
OPENCV_REF = "feature/csorchestrator-1.0-cuda"
"""The fork's branch ``cuda`` on csCMake's ``src`` layout, until the move to 1.0 is merged."""
CONTRIB_REF = "cuda"
"""The fork of the extra modules: read by opencv's build, no presets of its own."""

UBUNTUS = (OsVersion.UBUNTU_22_04, OsVersion.UBUNTU_24_04)
VARIANTS = (
    # Ninja, a configuration at a time: FindCUDA, which OpenCV compiles its kernels with, is older than Multi-Config
    *(
        cscmake.variant(Host.LINUX, ubuntu, Architecture.X64, compiler, Generator.NINJA)
        for ubuntu in UBUNTUS
        for compiler in (Compiler.GCC, Compiler.CLANG)
    ),
    # OpenCV compiles CUDA on Windows with MSVC only
    cscmake.variant(Host.WINDOWS, OsVersion.WINDOWS_10, Architecture.X64, Compiler.MSVC, Generator.VISUAL_STUDIO_2022),
)

# --- CUDA and cuDNN ---
# A new version: NVIDIA's lists say the version of each part, the archives and their sha256,
# <NVIDIA>/cuda/redist/redistrib_<CUDA>.json and <NVIDIA>/cudnn/redist/redistrib_<CUDNN>.json. The folders are in the
# presets of the fork of opencv too.
NVIDIA = "https://developer.download.nvidia.com/compute"
CUDA, NVCC = "13.3.1", "13.3.73"
"""The toolkit, and its compiler: what tells a 13.3.1 from a 13.3.0, both in a folder ``13.3``."""
CUDA_PACKAGES = {
    "cuda-nvcc-13-3": f"{NVCC}-1",
    "cuda-crt-13-3": f"{NVCC}-1",
    "libnvvm-13-3": f"{NVCC}-1",
    "libnvptxcompiler-13-3": f"{NVCC}-1",
    "cuda-cudart-13-3": "13.3.29-1",
    "cuda-cudart-dev-13-3": "13.3.29-1",
    "cuda-driver-dev-13-3": "13.3.29-1",
    "cccl-13-3": "13.3.3.4.1-1",
    "cuda-culibos-dev-13-3": "13.3.33-1",
    "libcublas-13-3": "13.6.0.2-1",
    "libcublas-dev-13-3": "13.6.0.2-1",
    "libcufft-13-3": "12.3.0.29-1",
    "libcufft-dev-13-3": "12.3.0.29-1",
    "libnpp-13-3": "13.1.2.81-1",
    "libnpp-dev-13-3": "13.1.2.81-1",
    "cuda-toolkit-13-3-config-common": "13.3.29-1",  # the link /usr/local/cuda
}
"""Of Ubuntu: the compiler and the libraries OpenCV uses, with what they depend on, so that all are of one release."""
CUDA_ARCHIVES = {
    "cuda_nvcc": (NVCC, "270214eaee58e49f8fca52a910a46afbfab227858e70897cba8afae10826280b"),
    "libnvvm": (NVCC, "ca8f11d5173ac16a166be8fafefbf9676542a097de1fce61b3f17696dffc1f27"),
    "cuda_crt": (NVCC, "9227ec7c80db10b7cb0d4ee71ed62ec7ae36e67890216413ab6f9afa35d577f0"),
    "cuda_cudart": ("13.3.29", "1feb7dd266813ffe8dbc24e115183a5ac35a4795c8d34aca0df85ab616b64d9c"),
    "cccl": ("13.3.3.4.1", "48fab83097a636c4119da28bd3c9c9af9327e34c1efed17a14449cc2956ca6d1"),
    "libcublas": ("13.6.0.2", "62e9fa30560c8f0a28e0cdcf9d6fc1fed347bcfab8847239b9ae1fdc1d86408a"),
    "libcufft": ("12.3.0.29", "83df908ae67e2b3a86201de8463562ab49dd9ee8b3b5efc3fdc2e681b14b5dd9"),
    "libnpp": ("13.1.2.81", "0be5a4898689840ae3d1afc6ae4afbd8d75eddbaa2ce112702593edfca08f523"),
}
"""Of Windows: the same parts."""
CUDNN, CUDNN_BUILD = "9.24.0", "9.24.0.43"
CUDNN_SHA256 = "88f72bd1ce384197cedbc68496c6052d7ff0bd9fd0b3c74470402cf737507e06"
CUDA_ROOT = "/usr/local/cuda-13.3"
CUDA_ROOT_WINDOWS = "C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v13.3"
CUDNN_ROOT_WINDOWS = f"C:/Program Files/NVIDIA/CUDNN/v{CUDNN}-cuda13"
"""Not the folder of NVIDIA's installer, whose layout is another."""


def script(*files: str, **values: str) -> str:
    """The scripts ``files`` of ``nvidia/`` in one, after the ``values`` they use: quoted the same in bash and, with a
    ``$`` before the name, in PowerShell."""
    sign = "$" if files[0].endswith(".ps1") else ""
    said = [f"{sign}{name}='{value}'" for name, value in values.items()]
    texts = [(Path(__file__).parent / "nvidia" / file).read_text(encoding="utf-8").strip() for file in files]
    return "\n".join((*said, *texts))


def unpack(root: str, archives: Mapping[str, str], folders: tuple[str, ...], variable: str = "") -> str:
    """The install of Windows: ``archives`` (url: sha256) in ``root``."""
    listed = ",\n".join(f"  @{{Url='{url}'; Sha256='{sha256}'}}" for url, sha256 in archives.items())
    quoted = ", ".join(f"'{folder}'" for folder in folders)
    values = f"$Archives=@(\n{listed}\n)\n$Folders=@({quoted})\n"
    return values + script("install.ps1", Root=root, Variable=variable)


def nvidia_software() -> tuple[SystemSoftware, ...]:
    """In the order they are installed."""
    cuda = SystemSoftware(
        "CUDA",
        CUDA,
        linux=Scripts(
            check=script("cuda-check.sh", ROOT=CUDA_ROOT, NVCC=NVCC),
            install=script(
                "repository.sh",
                "cuda-install.sh",
                PACKAGES=" ".join(f"{name}={version}" for name, version in CUDA_PACKAGES.items()),
            ),
        ),
        windows=Scripts(
            check=script("cuda-check.ps1", Root=CUDA_ROOT_WINDOWS, Nvcc=NVCC),
            install=unpack(
                CUDA_ROOT_WINDOWS,
                {
                    f"{NVIDIA}/cuda/redist/{part}/windows-x86_64/{part}-windows-x86_64-{version}-archive.zip": sha256
                    for part, (version, sha256) in CUDA_ARCHIVES.items()
                },
                ("bin", "bin/x64"),
                "CUDA_PATH",
            ),
        ),
    )
    archive = f"{NVIDIA}/cudnn/redist/cudnn/windows-x86_64/cudnn-windows-x86_64-{CUDNN_BUILD}_cuda13-archive.zip"
    cudnn = SystemSoftware(
        "cuDNN",
        CUDNN,
        linux=Scripts(
            check=script("cudnn-check.sh", PACKAGES_VERSION=f"{CUDNN_BUILD}-1"),
            install=script("repository.sh", "cudnn-install.sh", PACKAGES_VERSION=f"{CUDNN_BUILD}-1"),
        ),
        windows=Scripts(
            check=script("cudnn-check.ps1", Root=CUDNN_ROOT_WINDOWS, Version=CUDNN),
            install=unpack(
                CUDNN_ROOT_WINDOWS,
                {archive: CUDNN_SHA256},
                ("bin/x64",),
            ),
        ),
    )
    return cuda, cudnn


# --- the packages of Ubuntu ---
BUILD_PACKAGES = (
    "libavcodec-dev",
    "libavformat-dev",
    "libgstreamer-plugins-base1.0-dev",
    "libgstreamer1.0-dev",
    "libgtk-3-dev",
    "libjpeg-dev",
    "libopenexr-dev",
    "libpng-dev",
    "libswscale-dev",
    "libtbb-dev",
    "libtiff-dev",
    "libwebp-dev",
    "pkg-config",
)
"""To build OpenCV; its consumers do not need them."""

# What the libraries of OpenCV load: the consumers' too. As csopencvcpu's: the same modules and options, CUDA apart.
RUNTIME_PACKAGES = (
    "libfreetype6",
    "libgstreamer-plugins-base1.0-0",
    "libgstreamer1.0-0",
    "libharfbuzz0b",
    "libjpeg-turbo8",
    "libtbb12",
    "libwebp7",
    "libwebpdemux2",
    "libwebpmux3",
)
"""By the same name on every Ubuntu."""
RUNTIME_PACKAGES_OF = {
    OsVersion.UBUNTU_22_04: (
        "libavformat58",
        "libgtk-3-0",
        "libopenexr25",
        "libopenjp2-7",
        "libpng16-16",
        "libswscale5",
        "libtiff5",
    ),
    OsVersion.UBUNTU_24_04: (
        "libavformat60",
        "libgtk-3-0t64",
        "libopenexr-3-1-30",
        "libpng16-16t64",
        "libswscale7",
        "libtiff6",
    ),
}


def create_recipe() -> Recipe:
    p = Project("csopencvcuda", variants=VARIANTS, git=GIT, depth=1, version=VERSION)
    p.repo("csCMake", ref=CSCMAKE_REF)
    tpl = p.provider("third_party_base_libs", version="0.2.0-rc1")

    contrib = p.repo("opencv_contrib", ref=CONTRIB_REF)
    opencv = p.repo("opencv", ref=OPENCV_REF).build(CsCMake(DEBUG, RELEASE))
    opencv.depends_on(contrib, use=Use.SOURCE).depends_on(tpl["eigen3"], use=Use.BUILD_ONLY)

    opencv.system(software=nvidia_software())  # OpenCV's CMake package looks for them: its consumers' too
    opencv.system(apt=BUILD_PACKAGES, use=Use.BUILD_ONLY)
    # GStreamer's -dev needs it; named, so that apt takes it in place of the runner image's libunwind-14-dev
    opencv.system(apt=["libunwind-dev"], when=On(os_version=OsVersion.UBUNTU_22_04), use=Use.BUILD_ONLY)
    opencv.system(apt=RUNTIME_PACKAGES)
    for ubuntu, packages in RUNTIME_PACKAGES_OF.items():
        opencv.system(apt=packages, when=On(os_version=ubuntu))

    opencv.publish(version=OPENCV)  # OpenCV's version file has a name of its own
    return p.recipe(
        profiles=standard_profiles(),
        # Sunday 14:30 CET: hours long, so before the queue of the other projects (20:00)
        triggers=Triggers(branches=("main",), schedule="30 13 * * 0"),
        csorchestrator=FromGit("next"),
    )
