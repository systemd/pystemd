#!/usr/bin/env fbpython
# (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

from __future__ import annotations

import os
import unittest
from unittest.mock import MagicMock, patch

import pystemd.DBus
import pystemd.machine1
import pystemd.run
from pystemd.exceptions import PystemdRunError

# pystemd.run is the function; the module it was defined in is kept here
run_module = pystemd.run.__module__


@patch.object(run_module, "Unit", autospec=True)
@patch.object(run_module, "SDManager")
@patch.object(run_module, "DBus")
class TestRunDelegate(unittest.TestCase):
    def unit_properties(self, SDManager: MagicMock, **kwargs: object) -> dict:
        run_module.run(["/bin/true"], user_mode=False, **kwargs)
        manager = SDManager.return_value.__enter__.return_value
        (_name, _mode, properties), _ = manager.Manager.StartTransientUnit.call_args
        return properties

    def test_delegate_default_is_not_sent(self, DBus, SDManager, Unit) -> None:
        self.assertNotIn(b"Delegate", self.unit_properties(SDManager))

    def test_delegate_true(self, DBus, SDManager, Unit) -> None:
        self.assertIs(self.unit_properties(SDManager, delegate=True)[b"Delegate"], True)

    def test_delegate_false(self, DBus, SDManager, Unit) -> None:
        self.assertIs(
            self.unit_properties(SDManager, delegate=False)[b"Delegate"], False
        )

    def test_extra_still_wins(self, DBus, SDManager, Unit) -> None:
        properties = self.unit_properties(
            SDManager, delegate=True, extra={b"Delegate": False}
        )
        self.assertIs(properties[b"Delegate"], False)


@patch.object(pystemd.DBus, "Manager")
@patch.object(run_module, "DefaultSelector")
@patch.object(run_module, "Unit")
@patch.object(run_module, "SDManager")
@patch.object(run_module, "DBus")
class TestRunCollect(unittest.TestCase):
    def unit_properties(
        self, SDManager: MagicMock, Unit: MagicMock, **kwargs: object
    ) -> dict:
        # the process is gone: run(wait=True) stops waiting at the first poll
        Unit.return_value.Service.MainPID = 0
        Unit.return_value.Service.ExecMainStatus = 0
        run_module.run(["/bin/false"], user_mode=False, _wait_polling=0.01, **kwargs)
        manager = SDManager.return_value.__enter__.return_value
        (_name, _mode, properties), _ = manager.Manager.StartTransientUnit.call_args
        return properties

    def test_collect_wait_adds_ref(
        self, DBus, SDManager, Unit, Selector, Monitor
    ) -> None:
        # without the reference, systemd unloads the failed unit before
        # raise_on_fail reads its exit status (#36)
        properties = self.unit_properties(SDManager, Unit, collect=True, wait=True)
        self.assertEqual(properties[b"CollectMode"], b"inactive-or-failed")
        self.assertIs(properties[b"AddRef"], True)

    def test_collect_without_wait_does_not_add_ref(
        self, DBus, SDManager, Unit, Selector, Monitor
    ) -> None:
        properties = self.unit_properties(SDManager, Unit, collect=True)
        self.assertEqual(properties[b"CollectMode"], b"inactive-or-failed")
        self.assertNotIn(b"AddRef", properties)

    def test_wait_without_collect_does_not_add_ref(
        self, DBus, SDManager, Unit, Selector, Monitor
    ) -> None:
        properties = self.unit_properties(SDManager, Unit, wait=True)
        self.assertNotIn(b"AddRef", properties)

    def test_raise_on_fail(self, DBus, SDManager, Unit, Selector, Monitor) -> None:
        Unit.return_value.Service.MainPID = 0
        Unit.return_value.Service.ExecMainStatus = 1
        with self.assertRaisesRegex(PystemdRunError, "exited with status 1"):
            run_module.run(
                ["/bin/false"],
                user_mode=False,
                _wait_polling=0.01,
                wait=True,
                collect=True,
                raise_on_fail=True,
            )


@patch.object(run_module, "Unit")
@patch.object(run_module, "SDManager")
@patch.object(run_module, "DBusMachine")
@patch.object(run_module, "DBus")
class TestRunPty(unittest.TestCase):
    def setUp(self) -> None:
        # run() copies the window size of stdout, so stdout is a terminal too
        self.stdout_master, self.stdout = os.openpty()

    def tearDown(self) -> None:
        os.close(self.stdout_master)
        os.close(self.stdout)

    def assert_closed(self, *fds: int) -> None:
        for fd in fds:
            with self.assertRaises(OSError, msg=f"fd {fd} is still open"):
                os.fstat(fd)

    def run_with_pty(self, SDManager: MagicMock, **kwargs: object) -> dict:
        run_module.run(
            ["/bin/true"], user_mode=False, pty=True, stdout=self.stdout, **kwargs
        )
        manager = SDManager.return_value.__enter__.return_value
        (_name, _mode, properties), _ = manager.Manager.StartTransientUnit.call_args
        return properties

    def test_local_pty_fds_are_closed(self, DBus, DBusMachine, SDManager, Unit) -> None:
        ptys = []
        real_openpty = run_module.ptylib.openpty

        def openpty():
            ptys.append(real_openpty())
            return ptys[-1]

        with patch.object(run_module.ptylib, "openpty", side_effect=openpty):
            properties = self.run_with_pty(SDManager)

        self.assertEqual(len(ptys), 1)
        self.assertTrue(properties[b"TTYPath"].startswith(b"/dev/pts/"))
        self.assert_closed(*ptys[0])

    def test_machine_pty_follower_is_held_and_closed(
        self, DBus, DBusMachine, SDManager, Unit
    ) -> None:
        # machine1 hands out the pty master, the follower is only known by path
        master, follower = os.openpty()
        path = os.ttyname(follower).encode()
        os.close(follower)
        followers = []
        real_ioctl = run_module.fcntl.ioctl

        def ioctl(fd, request, arg=0, *args):
            result = real_ioctl(fd, request, arg, *args)
            if request == run_module.TIOCGPTPEER:
                self.assertEqual(os.ttyname(result).encode(), path)
                followers.append(result)
            return result

        with (
            patch.object(pystemd.machine1, "Machine") as Machine,
            patch.object(run_module.fcntl, "ioctl", side_effect=ioctl),
        ):
            m = Machine.return_value.__enter__.return_value
            m.Machine.OpenPTY.return_value = (master, path)
            properties = self.run_with_pty(SDManager, machine=b"container")

        self.assertEqual(properties[b"TTYPath"], path)
        self.assertEqual(len(followers), 1)
        self.assert_closed(master, *followers)
