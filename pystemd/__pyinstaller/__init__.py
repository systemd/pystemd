#
# Copyright (c) 2017-present, Facebook, Inc.
# All rights reserved.
#
# This source code is licensed under the license found in the LICENSE file in
# the root directory of this source tree.
#
"""
PyInstaller support: PyInstaller finds hook-pystemd.py in this directory
through the `pyinstaller40` entry point (see pyproject.toml), so pystemd works
in frozen apps without any `hiddenimports` in the app's spec file (#90).
"""

from __future__ import annotations

import os


def get_hook_dirs() -> list[str]:
    return [os.path.dirname(__file__)]
