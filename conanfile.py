from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import apply_conandata_patches, copy, export_conandata_patches, collect_libs, get, rmdir
from conan.tools.build import check_min_cppstd
import os

required_conan_version = ">=2.0"


class SimpleBLEConan(ConanFile):
    name = "simpleble"
    description = "The ultimate cross-platform library and bindings "
    "for Bluetooth Low Energy (BLE), designed for simplicity and ease of use"
    license = ("BUSL-1.1", "GPL-3.0")
    url = "https://github.com/simpleble/simpleble"
    homepage = "https://simpleble.org/"
    topics = ("Bluetooth", "BLE", "GAT")

    package_type = "library"
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "shared": [True, False],
        "fPIC": [True, False],
        # Plain option emulates a bluetooth adapter, used for debugging
        "plain": [True, False],
        "use_dbus": [True, False],
        "logging": [
            "VERBOSE",
            "DEBUG",
            "INFO",
            "WARN",
            "ERROR",
            "FATAL"
        ]
    }
    default_options = {
        "shared": False,
        "fPIC": True,
        "plain": False,
        "use_dbus": False,
        "logging": "INFO"
    }

    @property
    def _min_cppstd(self):
        return "20" if self.settings.os == "Windows" else "17"

    def export_sources(self):
        export_conandata_patches(self)

    def config_options(self):
        if self.settings.os == "Windows":
            del self.options.fPIC
            del self.options.use_dbus

    def configure(self):
        if self.options.shared:
            self.options.rm_safe("fPIC")

    def layout(self):
        cmake_layout(self, src_folder="src")

    def requirements(self):
        if self.settings.os == "Linux":
            self.requires("dbus/1.15.8")

    def validate(self):
        if self.settings.compiler.get_safe("cppstd"):
            check_min_cppstd(self, self._min_cppstd)

        if (self.settings.os == "Windows" and
            self.settings.compiler != "msvc" and
                self.options.shared):
            raise ConanInvalidConfiguration(
                "Building SimpleBLE as a shared library on Windows systems "
                "with non MSVC compiler is not supported. Please use MSVC "
                "compiler to build a shared library or build SimpleBLE as "
                "a static library instead")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.user_presets_path = False
        if self.settings.os == "Windows" and self.settings.compiler in ["gcc", "clang"]:
            tc.extra_cxxflags.append("-fcoroutines")
            tc.variables["CMAKE_WINDOWS_EXPORT_ALL_SYMBOLS"] = True
        tc.variables["BUILD_SHARED_LIBS"] = self.options.shared
        tc.variables["SIMPLEBLE_PLAIN"] = self.options.plain
        if self.options.get_safe("use_dbus"):
            tc.variables["SIMPLEBLE_USE_SESSION_DBUS"] = self.options.use_dbus
        tc.variables["SIMPLEBLE_LOG_LEVEL"] = self.options.logging
        tc.generate()

        deps = CMakeDeps(self)
        deps.generate()

    def build(self):
        apply_conandata_patches(self)

        cmake = CMake(self)
        cmake.configure(build_script_folder="simpleble")
        cmake.build()

    def package(self):
        copy(self, "LICENSE", src=self.source_folder,
             dst=os.path.join(self.package_folder, "licenses"))

        cmake = CMake(self)
        cmake.install()

        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))
        rmdir(self, os.path.join(self.package_folder, "lib", "pkgconfig"))

    def package_info(self):
        self.cpp_info.set_property("cmake_find_mode", "both")
        self.cpp_info.set_property("cmake_file_name", "simpleble")
        self.cpp_info.set_property("cmake_target_name", "simpleble::simpleble")
        self.cpp_info.libs = collect_libs(self)

        if self.settings.os in ("Linux", "FreeBSD"):
            self.cpp_info.system_libs.extend(["pthread"])
        elif self.settings.os == "Windows":
            self.cpp_info.system_libs.extend([
                "runtimeobject",
                "windowsapp"
            ])
