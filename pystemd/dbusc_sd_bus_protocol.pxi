# cython: language_level=3
#
# Copyright (c) 2017-present, Facebook, Inc.
# All rights reserved.
#
# This source code is licensed under the license found in the LICENSE file in
# the root directory of this source tree.
#

# systemd/sd-bus-protocol.h, and the union sd_bus_message_read_basic
# reads into (included by dbusc.pxd).

cdef extern from "systemd/sd-bus-protocol.h":
  ctypedef enum:
    _SD_BUS_MESSAGE_TYPE_INVALID
    SD_BUS_MESSAGE_METHOD_CALL
    SD_BUS_MESSAGE_METHOD_RETURN
    SD_BUS_MESSAGE_METHOD_ERROR
    SD_BUS_MESSAGE_SIGNAL
    _SD_BUS_MESSAGE_TYPE_MAX

  ctypedef enum:
    _SD_BUS_TYPE_INVALID
    SD_BUS_TYPE_BYTE
    SD_BUS_TYPE_BOOLEAN
    SD_BUS_TYPE_INT16
    SD_BUS_TYPE_UINT16
    SD_BUS_TYPE_INT32
    SD_BUS_TYPE_UINT32
    SD_BUS_TYPE_INT64
    SD_BUS_TYPE_UINT64
    SD_BUS_TYPE_DOUBLE
    SD_BUS_TYPE_STRING
    SD_BUS_TYPE_OBJECT_PATH
    SD_BUS_TYPE_SIGNATURE
    SD_BUS_TYPE_UNIX_FD
    SD_BUS_TYPE_ARRAY
    SD_BUS_TYPE_VARIANT
    SD_BUS_TYPE_STRUCT
    SD_BUS_TYPE_STRUCT_BEGIN
    SD_BUS_TYPE_STRUCT_END
    SD_BUS_TYPE_DICT_ENTRY
    SD_BUS_TYPE_DICT_ENTRY_BEGIN
    SD_BUS_TYPE_DICT_ENTRY_END

cdef union basic_data:
  uint8_t u8;
  uint16_t u16;
  int16_t s16;
  uint32_t u32;
  int32_t s32;
  uint64_t u64;
  int64_t s64;
  double d64;
  const char *string;
  int i;
