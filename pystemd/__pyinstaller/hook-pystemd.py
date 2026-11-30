#
# Copyright (c) 2017-present, Facebook, Inc.
# All rights reserved.
#
# This source code is licensed under the license found in the LICENSE file in
# the root directory of this source tree.
#
# pystemd's compiled modules import other pystemd modules (dbuslib imports
# pystemd.dbusexc and pystemd.utils, for instance) from C code, where
# PyInstaller's import analysis can't see them: collect them all (#90).

# pyrefly: ignore [missing-import]
from PyInstaller.utils.hooks import collect_submodules

hiddenimports = collect_submodules(
    "pystemd", filter=lambda name: not name.startswith("pystemd.__pyinstaller")
)
