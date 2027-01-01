# Installation

## Prerequisites

- Python >= 3.12
- pip and Git for installation from the repositories
- conda, for the environment of a development clone

## Using pip

Two sibling packages are required by Stelion: Hodegos, which resolves the workspace configuration, and `elenchos-profile`, which writes the job reports in the format SARIF. To install the three packages, with both dependencies at the commits pinned in the development environment, run:

```sh
pip install git+https://github.com/esther-poniatowski/hodegos.git@8b79ceea43169478ec1210c5670616b0de665b86 \
  'git+https://github.com/esther-poniatowski/elenchos.git@b4dce7bf2a4b2c78103cf19696597565170ac784#subdirectory=packages/profile-python' \
  git+https://github.com/esther-poniatowski/stelion.git
```

Stelion is not available on any conda channel. In a conda environment, install it with the same pip command.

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
