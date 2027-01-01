# Installation

## Prerequisites

- Python >= 3.12
- pip and Git for installation from the repositories
- conda, for the environment of a development clone

## Using pip

The command installs Stelion and the two dependencies pinned in the development environment. Hodegos resolves the workspace configuration. The package `elenchos-profile` writes job reports.

```sh
pip install git+https://github.com/esther-poniatowski/hodegos.git@8b79ceea43169478ec1210c5670616b0de665b86 \
  'git+https://github.com/esther-poniatowski/elenchos.git@b4dce7bf2a4b2c78103cf19696597565170ac784#subdirectory=packages/profile-python' \
  git+https://github.com/esther-poniatowski/stelion.git
```

No conda channel provides Stelion. In a conda environment, install it with the same pip command.

## From Source

1. Clone the repository:

   ```sh
   git clone https://github.com/esther-poniatowski/stelion.git
   ```

2. Create a dedicated environment and install:

   ```sh
   cd stelion
   conda env create -f environment.yml
   conda activate stelion
   pip install -e .
   ```
