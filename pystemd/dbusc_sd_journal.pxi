# cython: language_level=3
#
# Copyright (c) 2017-present, Facebook, Inc.
# All rights reserved.
#
# This source code is licensed under the license found in the LICENSE file in
# the root directory of this source tree.
#

# systemd/sd-journal.h (included by dbusc.pxd).

cdef extern from "systemd/sd-journal.h":
    int sd_journal_sendv(iovec *iov, int n);
