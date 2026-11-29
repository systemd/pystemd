#!/usr/bin/env python3
"""
systemctl start/stop/restart/enable/disable/mask, with pystemd.

    sudo python3 examples/manage_units.py

Writes a throwaway unit, pystemd-example.service, to /etc/systemd/system, takes
it through every step, then removes it. Each step prints the systemctl command
it stands for.
"""

import time
from pathlib import Path

from pystemd.systemd1 import Manager, Unit

NAME = "pystemd-example.service"
VENDOR_UNIT = "systemd-hostnamed.service"  # one that ships with systemd, to mask
UNIT_FILE = Path("/etc/systemd/system") / NAME
UNIT_FILE_TEXT = """\
[Unit]
Description=pystemd example

[Service]
ExecStart=/bin/sleep infinity

[Install]
WantedBy=multi-user.target
"""


def wait_for(unit, *states, timeout=10):
    """Start/Stop/Restart only queue a job: wait until the unit gets there."""
    deadline = time.monotonic() + timeout
    while unit.Unit.ActiveState.decode() not in states:
        if time.monotonic() > deadline:
            raise TimeoutError(f"{NAME} is still {unit.Unit.ActiveState.decode()}")
        time.sleep(0.1)


def step(command, result=None):
    print(f"{command:46} {result if result is not None else ''}")


def main():
    UNIT_FILE.write_text(UNIT_FILE_TEXT)
    try:
        with Manager() as manager:
            manager.Manager.Reload()  # systemd reads the new unit file
            step("systemctl daemon-reload")
            unit = Unit(NAME, _autoload=True)

            # enable: the [Install] symlinks, then a reload so systemd sees them
            _, changes = manager.Manager.EnableUnitFiles([NAME], False, True)
            manager.Manager.Reload()
            step(f"systemctl enable {NAME}", changes)
            step(f"systemctl is-enabled {NAME}", manager.Manager.GetUnitFileState(NAME))

            unit.Unit.Start("replace")
            wait_for(unit, "active")
            step(f"systemctl start {NAME}", f"pid {unit.Service.MainPID}")

            unit.Unit.Restart("replace")
            wait_for(unit, "active")
            step(f"systemctl restart {NAME}", f"pid {unit.Service.MainPID}")

            unit.Unit.Stop("replace")
            wait_for(unit, "inactive", "failed")
            step(f"systemctl stop {NAME}", unit.Unit.ActiveState)

            changes = manager.Manager.DisableUnitFiles([NAME], False)
            manager.Manager.Reload()
            step(f"systemctl disable {NAME}", changes)
            step(f"systemctl is-enabled {NAME}", manager.Manager.GetUnitFileState(NAME))

            # mask a vendor unit: a symlink to /dev/null in /etc (or /run with True)
            changes = manager.Manager.MaskUnitFiles([VENDOR_UNIT], False, False)
            manager.Manager.Reload()
            step(f"systemctl mask {VENDOR_UNIT}", changes)
            changes = manager.Manager.UnmaskUnitFiles([VENDOR_UNIT], False)
            manager.Manager.Reload()
            step(f"systemctl unmask {VENDOR_UNIT}", changes)
    finally:
        UNIT_FILE.unlink()
        with Manager() as manager:
            manager.Manager.Reload()


if __name__ == "__main__":
    main()
