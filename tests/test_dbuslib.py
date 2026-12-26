#!/usr/bin/env python3
#
# Copyright (c) 2017-present, Facebook, Inc.
# All rights reserved.
#
# This source code is licensed under the license found in the LICENSE file in
# the root directory of this source tree.
#

import errno
import os
import pathlib
import socket
import tempfile
from unittest import TestCase

from pystemd.dbusexc import (
    DBusBaseError,
    DBusConnectionRefusedError,
    DBusFileNotFoundError,
)
from pystemd.dbuslib import (
    DBus,
    DBusAddress,
    DBusMachine,
    DbusMessage,
    DBusRemote,
    apply_signature,
    path_decode,
    path_encode,
)


class TestEncode(TestCase):
    PREFIX = b"/org/freedesktop/systemd1/unit"
    EXTERNAL_ID = b"s1.service"
    ENCODED_PATH = b"/org/freedesktop/systemd1/unit/s1_2eservice"

    def test_encode(self):
        self.assertEqual(path_encode(self.PREFIX, self.EXTERNAL_ID), self.ENCODED_PATH)

    def test_weird_encode(self):
        self.assertEqual(path_encode(b"/o", self.EXTERNAL_ID), b"/o/s1_2eservice")

    def test_decode(self):
        self.assertEqual(path_decode(self.ENCODED_PATH, self.PREFIX), self.EXTERNAL_ID)

    def test_weird_decode(self):
        self.assertEqual(path_decode(b"/o/s1_2eservice", b"/o"), self.EXTERNAL_ID)

    def test_decode_other_prefix(self):
        self.assertEqual(
            path_decode(self.ENCODED_PATH, b"/org/freedesktop/login1"), b""
        )

    def test_encode_invalid_prefix(self):
        self.assertEqual(path_encode(b"not a path", self.EXTERNAL_ID), b"")


class TestDbusMessage(TestCase):
    def test_empty_message_headers_are_none(self):
        msg = DbusMessage()
        self.assertIsNone(msg.get_path())
        self.assertIsNone(msg.get_interface())
        self.assertIsNone(msg.get_member())
        self.assertIsNone(msg.get_destination())
        self.assertIsNone(msg.get_sender())

    def test_empty_message_process_reply_raises(self):
        with self.assertRaises(DBusBaseError):
            DbusMessage().process_reply(False)


class TestDBusLifecycle(TestCase):
    def test_close_unopened_bus(self):
        bus = DBus()
        bus.close()
        bus.close()

    def test_failed_open_then_close(self):
        # pyrefly: ignore [missing-argument]
        bus = DBusAddress(b"unix:path=/nonexistent/pystemd-test")
        with self.assertRaises(DBusFileNotFoundError):
            bus.open()
        bus.close()

    def test_machine_and_remote_take_str_and_bytes(self):
        for cls in (DBusMachine, DBusRemote):
            for name in ("host", b"host"):
                cls(name).close()


class TestUnixFd(TestCase):
    def test_received_fd_is_open_and_owned_by_the_caller(self):
        # GetConnectionCredentials() returns a pidfd as ProcessFD on dbus-broker
        # and recent dbus-daemon; sd-bus closes it when the reply is freed.
        bus = DBus()
        try:
            bus.open()
            credentials = bus.call_method(
                b"org.freedesktop.DBus",
                b"/org/freedesktop/DBus",
                b"org.freedesktop.DBus",
                b"GetConnectionCredentials",
                apply_signature(b"s", [b"org.freedesktop.DBus"]),
            ).body
        except DBusBaseError as e:
            self.skipTest(f"no system bus: {e}")
        finally:
            bus.close()

        if b"ProcessFD" not in credentials:
            self.skipTest("the bus doesn't return ProcessFD")

        fd = credentials[b"ProcessFD"]
        try:
            with open(f"/proc/self/fdinfo/{fd}") as fdinfo:
                pid = [line.split()[1] for line in fdinfo if line.startswith("Pid:")]
            self.assertEqual(pid, [str(credentials[b"ProcessID"])])
            self.assertFalse(os.get_inheritable(fd))
        finally:
            os.close(fd)


class TestDBusError(TestCase):
    def test_connecting_to_serverless_socket_raises_connection_refused_error(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            socket_path = pathlib.Path(temporary_directory) / "test_socket"
            with socket.socket(
                family=socket.AF_UNIX, type=socket.SOCK_STREAM
            ) as server:
                server.bind(bytes(socket_path))

                # pyrefly: ignore [missing-argument]
                dbus = DBusAddress(self.dbus_address_from_unix_socket_path(socket_path))
                with self.assertRaises(DBusConnectionRefusedError) as expectation:
                    dbus.open()
                self.assertEqual(expectation.exception.errno, -errno.ECONNREFUSED)

    def test_connecting_to_missing_socket_raises_file_not_found_error(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            socket_path = pathlib.Path(temporary_directory) / "test_socket"
            # pyrefly: ignore [missing-argument]
            dbus = DBusAddress(self.dbus_address_from_unix_socket_path(socket_path))
            with self.assertRaises(DBusFileNotFoundError) as expectation:
                dbus.open()
            self.assertEqual(expectation.exception.errno, -errno.ENOENT)

    @staticmethod
    def dbus_address_from_unix_socket_path(socket_path: pathlib.Path) -> bytes:
        return b"unix:path=" + bytes(socket_path)
