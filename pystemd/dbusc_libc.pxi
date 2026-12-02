# cython: language_level=3
#
# Copyright (c) 2017-present, Facebook, Inc.
# All rights reserved.
#
# This source code is licensed under the license found in the LICENSE file in
# the root directory of this source tree.
#

# C library and kernel declarations used by pystemd (included by dbusc.pxd).

cdef extern from "sys/uio.h":
    cdef struct iovec:
        void * iov_base
        size_t iov_len


cdef extern from "sys/syscall.h":
    int __NR_setns
    long syscall(long number, ...)


cdef extern from 'stdbool.h':
  pass
