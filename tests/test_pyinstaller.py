#!/usr/bin/env python3
#
# Copyright (c) 2017-present, Facebook, Inc.
# All rights reserved.
#
# This source code is licensed under the license found in the LICENSE file in
# the root directory of this source tree.
#

from pathlib import Path
from unittest import TestCase

from pystemd.__pyinstaller import get_hook_dirs


class TestPyInstallerHook(TestCase):
    def test_hook_dir(self):
        (hook_dir,) = get_hook_dirs()
        self.assertTrue((Path(hook_dir) / "hook-pystemd.py").is_file())

    def test_entry_point(self):
        # no tomllib: distro packages also run the tests on Python < 3.11
        pyproject = (Path(__file__).parent.parent / "pyproject.toml").read_text()
        self.assertIn("[project.entry-points.pyinstaller40]", pyproject)
        self.assertIn('hook-dirs = "pystemd.__pyinstaller:get_hook_dirs"', pyproject)
