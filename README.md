# ROS2 Template C++ Package
![Logo](docs/media/logo.svg)

This package was designed as a starting point for building a ROS2 C++ package with:

- automatically configuring cmake file
- pre-defined structures and conventions for namespacing and code structures
- adherence to ROS2 design conventions
- pre-included doxygen configuration with easy to use and stylish output
- pre-defined github actions to build the documentation and deploy it to github.io

It is highly recommended that you complete the following checklist before you make public a repository derived from this package.

## Renaming the Package

When you create a repository with GitHub's **Use this template** button, the package is named after your repository. For example, a repository called `My-Sonar-Driver` gets a package called `my_sonar_driver`.

This takes about a minute, and adds a commit called "Rename the package" to your new repository. Wait for that commit before you clone the repository. If you already cloned it, run `git pull`. If the commit doesn't appear, look for an error in the **Actions** tab of your repository, or rename the package yourself.

To choose a different name, or to rename the package later, run this in the top folder of your repository:

```bash
python3 rename_package.py my_new_package
```

This renames the package, its interfaces package, their folders and the C++ namespace, and updates the name everywhere it is used, including in this file. Commit your work first. The script stages its changes but doesn't commit them, so you can review them with `git diff --staged` or undo them with `git reset --hard`.

## Setting the Version

The version number is set in the main package's `package.xml`. The build and the documentation read it from there. To change it, run this in the top folder of your repository:

```bash
python3 set_version.py 1.2.0
```

This also updates the interfaces package and `CITATION.cff`, including the release date. It then prints the commands to commit, tag and push the release. GitHub checks that all of these versions match each time you push, and that a release tag such as `v1.2.0` matches them too.

A new package starts with the version of the template, so set your own before your first release.

## Using the Library from Another Package

The code in `src/` and `include/` is built into a shared library that other packages can link to.

1. Add the dependency to the other package's `package.xml`:

   ```xml
   <depend>template_pkg</depend>
   ```

2. Find and link the library in its `CMakeLists.txt`, after the `add_executable` or `add_library` line for your target:

   ```cmake
   find_package(template_pkg REQUIRED)
   target_link_libraries(my_node PUBLIC template_pkg::template_pkg)
   ```

3. Include the headers in your code:

   ```cpp
   #include <template_pkg/minimal_publisher_node.hpp>

   auto node = std::make_shared<template_pkg::MinimalPublisherNode>();
   ```

The dependencies of `template_pkg`, such as `rclcpp`, are linked automatically.

If the other package was also made from this template, you only need to add `template_pkg` to `ROS_DEPENDS` at the top of its `CMakeLists.txt` instead of step 2.

## Public Repository Checklist

### Requirements

All public repositories for this organization must comply with the following checklist. If they do not, an administrator will make your repository private until it complies.

- **`README.md` file:** Every package must have a `README.md` file in the root of the repository. The readme must describe, at least, the following:
  - The name of the package
  - A few sentences briefly describing what the package is for
  - Installation instructions detailed enough to be executed by a novice linux/ROS user
  - A quick start guide or hello world

  A [README template](#readme-template) is available below.

- **`CONTRIBUTING.md` file:** This file describes how to contribute to the project. A default [CONTRIBUTING.md](CONTRIBUTING.md) is available here. It can be modified as necessary.
- **`LICENSE` file:** A license file should be included (the license file in this package has some options).
- **Semantic Versioning:** The repo must adhere to [Semantic Versioning 2.0](https://semver.org/).
- **An initial tagged release:**
  - If the project is ready to ship, include an initial release with `v1.0.0`
  - Pre-release code may be shared and must be tagged as `v0.x.y`
- **All code in the master branch must ALWAYS be deployable**

### Highly Encouraged

- **Adherence to our [Style Guide](https://usf-comit.github.io/development-conventions/style_guide.html):** This is especially recommended if you are starting a new project. If you are migrating an old one, it can be overlooked.
- **Use of GitFlow:** Follow our [guidelines on version control](https://usf-comit.github.io/development-conventions/version_control.html) and the [branching strategy](CONTRIBUTING.md#branching-strategy) for more info

### Suggested

- Issues template
- Doxygen documentation for C++ code (a template can be found in this package)

---

# README template

A few lines describing what your project is and what it does. A picture of your software in action is highly recommended.

## Installation

How to install the package without compilation.

## Compiling

How to compile the package including dependencies and nicely formatted commands. This section should be geared toward developers and collaborators.

```bash
sudo make install
```

## Running the package

A basic hello world use of your package.

## Parameters

A description of the ros parameters for your package. It would be good to update the config directory too with some example yaml.

## Services

A description of any ros services your package uses.

## Contributing

Thank you for considering a contribution to this package. Please review our [CONTRIBUTING](CONTRIBUTING.md) guidelines to get started.
