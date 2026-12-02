# cython: language_level=3
#
# Copyright (c) 2017-present, Facebook, Inc.
# All rights reserved.
#
# This source code is licensed under the license found in the LICENSE file in
# the root directory of this source tree.
#

from posix.types cimport pid_t

from libc.stdint cimport (
    int16_t,
    int32_t,
    int64_t,
    uint8_t,
    uint16_t,
    uint32_t,
    uint64_t,
)

# Declarations from libsystemd and libc, one file per header. The .pyx
# modules `cimport pystemd.dbusc as dbusc` and use all of them through it.
include "dbusc_libc.pxi"
include "dbusc_sd_journal.pxi"
include "dbusc_sd_daemon.pxi"
include "dbusc_sd_bus.pxi"
include "dbusc_sd_bus_protocol.pxi"
