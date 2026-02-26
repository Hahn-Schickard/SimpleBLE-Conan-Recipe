# SimpleBLE Conan Package Recipe

This repository provides the recipe for creating a [Conan Package](https://conan.io/) for the [SimpleBLE](https://github.com/simpleble/simpleble) project.

## Available Configuration Options

* `shared` - builds dynamically linked targets, not available for Windows systems
* `fPIC` - enables Position Independent Code, used in conjunction with `shared`
* `plain` - enables the use if dummy Bluetooth backends (disables the real ones), used for debugging
* `use_dbus` - forces DBus session usage, only for Linux systems
* `logging` - configures the logging level, available values: `VERBOSE`, `DEBUG`, `INFO`, `WARN`, `ERROR`, `FATAL`

## Requirements
### General 
 - C++ compiler with C++17 support (Windows requires C++20)
 - Conan v2.0 and newer
 - Python 3.7 and newer

### Windows
 - [WinRT](https://learn.microsoft.com/en-us/windows/uwp/cpp-and-winrt-apis/)
 - [Windows SDK](https://developer.microsoft.com/en-us/windows/downloads/windows-sdk/) (Version 10.0.19041.0 or higher)

### MacOS
 - macOS 13.0 and newer
 - [Xcode Command Line Tools](https://developer.apple.com/xcode/resources/) 

### Android 
 - API 31 or newer 
 - [Android Studio](https://developer.android.com/studio)
 - [Android NDK](https://developer.android.com/ndk) (Version 25 or higher; older versions may work but are untested)

### iOS 
 - iOS 15.8 and newer

## Building the package
> [!IMPORTANT] 
> Only run the following commands **inside** the root directory of this project.

> [!WARNING]
> Running the following commands outside the root directory of this project will either fail or create conan packages for other conan recipes.

To build the package locally, run the following command inside the project root:

`conan create . --version=0.12.1 --user=hahn-schickard --channel=stable --build=missing`

## Using the package
> [!IMPORTANT] 
> **DO NOT** use the following instructions inside this project directory. 
> Only run the following commands outside this project directory. 

> [!WARNING]
> Running the following commands inside this project directory fail since this project is recipe.

To consume the package, define either `conanfile.txt` or `conanfile.py` files in your project and use conan to install the package. 

This can be done by running the following in your project directory: 

`conan install . --output-folder=build --build=missing`

This will install all of the dependencies inside the `build` directory, from which you can run the following cmake command to generate your build rules:

`cmake .. -DCMAKE_TOOLCHAIN_FILE="conan_toolchain.cmake"`

And once that is successful, the following cmake command to build your project: 

`cmake --build .`

### Conanfile
#### Conanfile.txt

```ini
[requires]
simpleble/0.12.1@hahn-schickard/stable

[generators]
CMakeDeps
CMakeToolchain

[layout]
cmake_layout

[options]
simpleble/*:shared=False
simpleble/*:fPIC=False
simpleble/*:plain=False
simpleble/*:use_dbus=False
simpleble/*:logging="INFO"
```

#### Conanfile.py

```python
from conan import ConanFile
from conan.tools.cmake import cmake_layout


class ExampleRecipe(ConanFile):
    settings = "os", "compiler", "build_type", "arch"
    generators = "CMakeDeps", "CMakeToolchain"

    def requirements(self):
        self.requires("simpleble/0.12.1@hahn-schickard/stable")

     def configure(self):
        self.options["simpleble/*"].shared = False
        self.options["simpleble/*"].fPIC = False
        self.options["simpleble/*"].plain = False
        self.options["simpleble/*"].use_dbus = False
        self.options["simpleble/*"].logging = "INFO"

    def layout(self):
        cmake_layout(self)
```

### Cmake

Once installed, conan will provide the cmake package and targets. This will be exposed as a standard CMake package. 

Add the following line to your `CMakeLists.txt` to find the package: 

```cmake
find_package(simpleble REQUIRED)
```

Add the following line to your `CMakeLists.txt` to link the library to your target:

```cmake
target_link_libraries(${YOUR_TARGET} simpleble::simpleble)
```
