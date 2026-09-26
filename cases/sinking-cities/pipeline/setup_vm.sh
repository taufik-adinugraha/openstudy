#!/usr/bin/env bash
# Research-VM environment for cases/sinking-cities (Ubuntu 26.04, Python 3.14).
# GDAL Python bindings come from apt (python3-gdal 3.12); the case venv sees them through
# --system-site-packages. LiCSBAS is the pinned checkout at cases/jakarta-sinking/tools/LiCSBAS (a145e6c).
set -euo pipefail
cd "$(dirname "$0")/.."
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q python3-gdal gdal-bin python3-numpy python3-scipy \
  python3-h5py python3-matplotlib python3-astropy python3-statsmodels python3-netcdf4 python3-bottleneck \
  python3-psutil python3-bs4 python3-requests python3-pyproj python3-venv
export PATH=$HOME/.local/bin:$PATH
[ -d .venv ] || uv venv -q --system-site-packages --python /usr/bin/python3.14 .venv
VIRTUAL_ENV=.venv uv pip install -q cmcrameri colorcet hyp3_sdk asf_search mintpy rasterio xarray   # xarray: LiCSBAS step 12
LB=../jakarta-sinking/tools/LiCSBAS
[ -d "$LB" ] || { git clone -q https://github.com/comet-licsar/LiCSBAS "$LB"; git -C "$LB" checkout -q a145e6c; }
test "$(git -C "$LB" rev-parse --short=7 HEAD)" = a145e6c
.venv/bin/python -c "from osgeo import gdal, gdal_array; import mintpy, hyp3_sdk; print('ok', gdal.__version__)"
