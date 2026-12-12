import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from setuptools import Extension, setup
from setuptools.command.build_ext import build_ext


class CMakeExtension(Extension):
    def __init__(self, name):
        super().__init__(name, sources=[])


class CMakeBuild(build_ext):
    def build_extension(self, ext):
        source_dir = Path(__file__).parent.resolve()
        ext_dir = Path(self.get_ext_fullpath(ext.name)).parent.resolve()
        build_dir = Path(self.build_temp).resolve() / ext.name
        ext_dir.mkdir(parents=True, exist_ok=True)
        build_dir.mkdir(parents=True, exist_ok=True)

        cmake = os.environ.get("CMAKE_EXECUTABLE") or shutil.which("cmake")
        if not cmake:
            try:
                import cmake as cmake_package

                cmake = str(Path(cmake_package.CMAKE_BIN_DIR) / "cmake")
            except ImportError as error:
                raise RuntimeError("CMake 3.14 or newer is required") from error

        build_type = "Debug" if self.debug else "Release"
        configure_args = [
            f"-DCMAKE_BUILD_TYPE={build_type}",
            f"-DPython_EXECUTABLE={sys.executable}",
            "-DRAMULATOR_PYTHON_BINDINGS=ON",
            "-DRAMULATOR_PYTHON_TEST_MODULE=OFF",
            f"-DRAMULATOR_LIBRARY_OUTPUT_DIRECTORY={ext_dir}",
            f"-DRAMULATOR_PYTHON_OUTPUT_DIRECTORY={ext_dir}",
        ]
        configure_args.extend(shlex.split(os.environ.get("CMAKE_ARGS", "")))

        jobs = os.environ.get("CMAKE_BUILD_PARALLEL_LEVEL")
        if not jobs:
            jobs = str(max(1, min(4, os.cpu_count() or 1)))

        subprocess.run(
            [cmake, "-S", str(source_dir), "-B", str(build_dir), *configure_args],
            check=True,
        )
        subprocess.run(
            [
                cmake,
                "--build",
                str(build_dir),
                "--config",
                build_type,
                "--target",
                "_ramulator",
                "--parallel",
                jobs,
            ],
            check=True,
        )


setup(
    ext_modules=[CMakeExtension("ramulator._ramulator")],
    cmdclass={"build_ext": CMakeBuild},
    zip_safe=False,
)
