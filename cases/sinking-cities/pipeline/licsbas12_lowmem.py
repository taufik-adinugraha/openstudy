"""Run LiCSBAS12_loop_closure.py (pinned commit a145e6c, code unchanged) with its three pixel x pixel x
interferogram cubes held in disk-backed memory maps instead of RAM (decision B3b).

At a145e6c the fourth pass allocates a boolean cube and two int8 cubes of length x width x n_ifg (1.65 GB for a
641 x 641 clip with 1,340 pairs), which the research VM cannot hold beside the other jobs. The cubes are only
read and written as [:, :, pair] slices, so they are created in Fortran order (each slice contiguous) on disk.
Values and outputs are unchanged; only where the arrays live changes.

    python licsbas12_lowmem.py CUBE_DIR -- <LiCSBAS12 arguments>
"""

from __future__ import annotations

import atexit
import os
import runpy
import shutil
import sys
import tempfile

import numpy as np

LIMIT = 5e7            # arrays with more cells than this, and three dimensions, go to disk
_zeros, _full = np.zeros, np.full
_dir = None


def _memmap(shape, dtype, fill=None):
    fd, path = tempfile.mkstemp(dir=_dir, suffix=".cube")
    os.close(fd)
    mm = np.memmap(path, dtype=dtype, mode="w+", shape=shape, order="F")
    if fill is not None and fill != 0:
        mm[...] = fill
    return mm


def zeros(shape, dtype=float, order="C", **kw):
    if isinstance(shape, tuple) and len(shape) == 3 and float(np.prod(shape)) > LIMIT and not kw:
        return _memmap(shape, np.dtype(dtype))
    return _zeros(shape, dtype=dtype, order=order, **kw)


def full(shape, fill_value, dtype=None, order="C", **kw):
    if isinstance(shape, tuple) and len(shape) == 3 and float(np.prod(shape)) > LIMIT and not kw:
        return _memmap(shape, np.dtype(dtype) if dtype is not None else np.array(fill_value).dtype, fill_value)
    return _full(shape, fill_value, dtype=dtype, order=order, **kw)


def main() -> None:
    global _dir
    cube_root = sys.argv[1]
    assert sys.argv[2] == "--"
    os.makedirs(cube_root, exist_ok=True)
    for old in os.listdir(cube_root):                 # arrays left by an interrupted run
        if old.startswith("lb12_"):
            shutil.rmtree(os.path.join(cube_root, old), True)
    _dir = tempfile.mkdtemp(dir=cube_root, prefix="lb12_")
    atexit.register(shutil.rmtree, _dir, True)
    np.zeros, np.full = zeros, full
    script = shutil.which("LiCSBAS12_loop_closure.py")
    sys.argv = [script] + sys.argv[3:]
    runpy.run_path(script, run_name="__main__")


if __name__ == "__main__":
    main()
