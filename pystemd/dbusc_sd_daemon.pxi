# cython: language_level=3
#
# Copyright (c) 2017-present, Facebook, Inc.
# All rights reserved.
#
# This source code is licensed under the license found in the LICENSE file in
# the root directory of this source tree.
#

# systemd/sd-daemon.h (included by dbusc.pxd).

cdef extern from "systemd/sd-daemon.h":
  int SD_LISTEN_FDS_START
  int sd_listen_fds(int unset_environment)
  int sd_notify(int unset_environment, const char *state)
  int sd_pid_notify_with_fds(pid_t pid, int unset_environment, const char *state,
                             const int *fds, unsigned n_fds)
  int sd_listen_fds_with_names(int unset_environment, char ***names)
  int sd_booted()
  int sd_watchdog_enabled(int unset_environment, uint64_t *usec)
