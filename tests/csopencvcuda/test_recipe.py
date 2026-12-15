"""The recipe: what it builds and releases, and what its consumers need of the system."""

import subprocess
import sys

import pytest
from csorchestrator.domain.package import Package
from csorchestrator.domain.platform import Compiler, Host
from csorchestrator.domain.system import Needed, SystemSoftware, needed_by

from csopencvcuda_project import (
    BUILD_PACKAGES,
    CUDA_ARCHIVES,
    CUDA_PACKAGES,
    OPENCV,
    UBUNTUS,
    VARIANTS,
    VERSION,
    create_recipe,
    nvidia_software,
)


def _needed() -> list[tuple[Host, Needed]]:
    (opencv,) = create_recipe().published
    platforms = [v.platform for v in VARIANTS if v.platform is not None]
    return [(p.host, needed_by(opencv.system, p, "opencv")) for p in platforms]


def test_the_release_is_opencv_alone() -> None:
    (opencv,) = create_recipe().published
    assert (opencv.repo, opencv.package) == ("opencv", Package.BINARIES)
    assert opencv.depends == () and opencv.uses == ()  # eigen3 and opencv_contrib: to build it
    assert VERSION.startswith(f"{OPENCV}-cuda.")


def test_the_consumers_have_cuda_and_what_the_libraries_load() -> None:
    """In every variant; nothing of what only builds OpenCV."""
    for host, needed in _needed():
        assert [s.title for s in needed.software] == ["CUDA 13.3.1", "cuDNN 9.24.0"]  # cuDNN after CUDA
        names = {p.name for p in needed.apt}
        assert not names & set(BUILD_PACKAGES) and not any(n.endswith("-dev") for n in names)
        assert any(n.startswith("libavformat") for n in names) is (host is Host.LINUX)


def test_what_is_built() -> None:
    built = {(v.platform.os_version, v.platform.compiler) for v in VARIANTS if v.platform is not None}
    assert {(u, c) for u in UBUNTUS for c in (Compiler.GCC, Compiler.CLANG)} < built
    assert len(built) == len(VARIANTS) == 5


def test_the_parts_of_cuda_are_of_one_release() -> None:
    """The same version on Ubuntu and on Windows, part by part."""
    ubuntu = {name.removesuffix("-13-3").replace("-", "_"): v.removesuffix("-1") for name, v in CUDA_PACKAGES.items()}
    both = ubuntu.keys() & CUDA_ARCHIVES.keys()
    assert both == {"cuda_nvcc", "libnvvm", "cuda_crt", "cuda_cudart", "cccl", "libcublas", "libcufft", "libnpp"}
    assert {part: ubuntu[part] for part in both} == {part: CUDA_ARCHIVES[part][0] for part in both}


@pytest.mark.skipif(sys.platform == "win32", reason="bash")
@pytest.mark.parametrize("software", nvidia_software(), ids=lambda s: s.name)
def test_the_scripts_of_ubuntu_are_bash(software: SystemSoftware) -> None:
    assert software.problem() is None and software.linux is not None
    for text in (software.linux.check, software.linux.install):
        read = subprocess.run(["bash", "-n"], input=text, text=True, capture_output=True, check=False)
        assert read.returncode == 0, read.stderr
