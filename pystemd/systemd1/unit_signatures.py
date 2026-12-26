#
# Copyright (c) 2017-present, Facebook, Inc.
# All rights reserved.
#
# This source code is licensed under the license found in the LICENSE file in
# the root directory of this source tree.
#

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from typing import Any, Union

from pystemd.dbuslib import apply_signature
from pystemd.utils import x2char_star

# What KNOWN_UNIT_SIGNATURES maps a property to: its D-Bus signature, or a
# function (name, value) -> (name, signature, value) that converts it to
# another property (e.g. RuntimeMaxSec in seconds -> RuntimeMaxUSec).
# Union, not |: distro packages also run on Python 3.9.
UnitSignature = Union[bytes, Callable[[bytes, Any], tuple[bytes, bytes, Any]]]

# This is where we add the units and signatures, we steal most of this from
# https://github.com/systemd/systemd/tree/master/src/core/ any of the dbus-*.c
# has that data.

# This dict should have a key, value, where value should be either a byte (
# the signatute) or a callable that returns a tuple of key, signature, value.
# please note that this is not recursive.

KNOWN_UNIT_SIGNATURES: dict[bytes, UnitSignature] = {
    b"Service": b"s",
    b"Requires": b"as",
    b"Requisite": b"as",
    b"Wants": b"as",
    b"BindsTo": b"as",
    b"PartOf": b"as",
    b"RequiredBy": b"as",
    b"RequisiteOf": b"as",
    b"WantedBy": b"as",
    b"BoundBy": b"as",
    b"ConsistsOf": b"as",
    b"Conflicts": b"as",
    b"ConflictedBy": b"as",
    b"Before": b"as",
    b"After": b"as",
    b"OnFailure": b"as",
    b"Triggers": b"as",
    b"TriggeredBy": b"as",
    b"PropagatesReloadTo": b"as",
    b"ReloadPropagatedFrom": b"as",
    b"JoinsNamespaceOf": b"as",
    b"RequiresMountsFor": b"as",
    b"Documentation": b"as",
    b"SourcePath": b"s",
    b"StopWhenUnneeded": b"b",
    b"RefuseManualStart": b"b",
    b"RefuseManualStop": b"b",
    b"AllowIsolate": b"b",
    b"DefaultDependencies": b"b",
    b"OnFailureJobMode": b"s",
    b"IgnoreOnIsolate": b"b",
    b"JobTimeoutAction": b"s",
    b"JobTimeoutRebootArgument": b"s",
    b"Conditions": b"a(sbbsi)",
    b"Asserts": b"a(sbbsi)",
    b"FailureAction": b"s",
    b"SuccessAction": b"s",
    b"RebootArgument": b"s",
    b"CollectMode": b"s",
    # transient units only: keep the unit loaded while the D-Bus client that
    # created it is connected, even if CollectMode would unload it.
    b"AddRef": b"b",
    b"User": b"s",
    b"Type": b"s",
    b"Group": b"s",
    b"Nice": b"i",
    b"DynamicUser": b"b",
    b"Personality": b"s",
    b"Description": b"s",
    b"FileDescriptorStoreMax": b"u",
    b"FileDescriptorStorePreserve": b"s",
    b"NotifyAccess": b"s",
    b"BusName": b"s",
    b"RemainAfterExit": b"b",
    b"NoNewPrivileges": b"b",
    b"RootDirectoryStartOnly": b"b",
    b"PermissionsStartOnly": b"b",
    # exec_command
    b"ExecStartPre": b"a(sasb)",
    b"ExecStart": b"a(sasb)",
    b"ExecStartPost": b"a(sasb)",
    b"ExecReload": b"a(sasb)",
    b"ExecStop": b"a(sasb)",
    b"ExecStopPost": b"a(sasb)",
    # execute properties
    b"AmbientCapabilities": b"t",
    b"UtmpIdentifier": b"s",
    b"UtmpMode": b"s",
    b"PAMName": b"s",
    b"SELinuxContext": b"s",
    b"KeyringMode": b"s",
    b"SyslogLevelPrefix": b"b",
    b"MemoryDenyWriteExecute": b"b",
    b"RestrictRealtime": b"b",
    b"RemoveIPC": b"b",
    b"MountAPIVFS": b"b",
    b"CPUSchedulingResetOnFork": b"b",
    b"LockPersonality": b"b",
    b"SupplementaryGroups": b"as",
    b"SystemCallArchitectures": b"as",
    b"SystemCallErrorNumber": b"i",
    b"SystemCallFilter": b"(bas)",
    # timeouts
    b"RuntimeMaxUSec": b"t",
    b"RuntimeMaxSec": lambda _, value: (b"RuntimeMaxUSec", b"t", int(value * 10**6)),
    b"WatchdogUSec": b"t",
    b"WatchdogSec": lambda _, value: (b"WatchdogUSec", b"t", int(value * 10**6)),
    b"TimeoutStopUSec": b"t",
    b"TimeoutStopSec": lambda _, value: (
        b"TimeoutStopUSec",
        b"t",
        int(value * 10**6),
    ),
    b"TimeoutStartUSec": b"t",
    b"TimeoutStartSec": lambda _, value: (
        b"TimeoutStartUSec",
        b"t",
        int(value * 10**6),
    ),
    # syslog
    b"SyslogIdentifier": b"s",
    # stdio signatures
    b"StandardInput": b"s",
    b"StandardOutput": b"s",
    b"StandardError": b"s",
    b"TTYPath": b"s",
    b"TTYReset": b"b",
    b"TTYVHangup": b"b",
    b"TTYVTDisallocate": b"b",
    b"IgnoreSIGPIPE": b"b",
    b"StandardInputFileDescriptor": b"h",
    b"StandardOutputFile": b"s",
    b"StandardOutputFileToAppend": b"s",
    b"StandardOutputFileDescriptor": b"h",
    b"StandardErrorFile": b"s",
    b"StandardErrorFileToAppend": b"s",
    b"StandardErrorFileDescriptor": b"h",
    b"StandardInputData": b"ay",
    b"Environment": b"as",
    b"PassEnvironment": b"as",
    b"UnsetEnvironment": b"as",
    b"EnvironmentFiles": b"a(sb)",
    # timer signatures
    b"OnActiveSec": b"t",
    b"RemainAfterElapse": b"b",
    b"OnUnitActiveSec": b"t",
    b"OnCalendar": b"s",
    b"OnStartupSec": b"t",
    b"OnBootSec": b"t",
    b"OnUnitInactiveSec": b"t",
    # paths config
    b"WorkingDirectory": b"s",
    b"RootDirectory": b"s",
    b"RootImage": b"s",
    # binds and paths
    b"BindPaths": b"a(ssbt)",
    b"BindReadOnlyPaths": b"a(ssbt)",
    b"ReadWritePaths": b"as",
    b"ReadOnlyPaths": b"as",
    b"ReadWriteDirectories": b"as",
    b"ReadOnlyDirectories": b"as",
    b"InaccessibleDirectories": b"as",
    b"InaccessiblePaths": b"as",
    b"TemporaryFileSystem": b"a(ss)",
    b"MountFlags": b"t",
    b"StateDirectory": b"as",
    b"CacheDirectory": b"as",
    b"LogsDirectory": b"as",
    b"RuntimeDirectory": b"as",
    b"RuntimeDirectoryPreserve": b"s",
    b"ConfigurationDirectory": b"as",
    b"PrivateDevices": b"b",
    b"PrivateIPC": b"b",
    b"PrivateMounts": b"b",
    b"PrivateNetwork": b"b",
    b"PrivatePIDs": b"s",
    b"PrivateTmp": b"b",
    b"PrivateUsers": b"b",
    b"ProtectHostnameEx": b"(ss)",
    b"ProtectKernelTunables": b"b",
    b"ProtectKernelModules": b"b",
    b"ProtectControlGroups": b"b",
    b"ProtectHome": b"s",
    b"ProtectSystem": b"s",
    # systemd.kill
    b"KillMode": b"s",
    b"KillSignal": b"i",
    b"SendSIGHUP": b"b",
    b"SendSIGKILL": b"b",
    b"RestartPreventExitStatus": b"(aiai)",
    b"RestartForceExitStatus": b"(aiai)",
    b"SuccessExitStatus": b"(aiai)",
    b"Restart": b"s",
    b"RestartUSec": b"t",
    b"RestartSec": lambda _, value: (b"RestartUSec", b"t", int(value * 10**6)),
    # Limits
    b"LimitCPU": b"t",
    b"LimitCPUSoft": b"t",
    b"LimitFSIZE": b"t",
    b"LimitFSIZESoft": b"t",
    b"LimitDATA": b"t",
    b"LimitDATASoft": b"t",
    b"LimitSTACK": b"t",
    b"LimitSTACKSoft": b"t",
    b"LimitCORE": b"t",
    b"LimitCORESoft": b"t",
    b"LimitRSS": b"t",
    b"LimitRSSSoft": b"t",
    b"LimitNOFILE": b"t",
    b"LimitNOFILESoft": b"t",
    b"LimitAS": b"t",
    b"LimitASSoft": b"t",
    b"LimitNPROC": b"t",
    b"LimitNPROCSoft": b"t",
    b"LimitMEMLOCK": b"t",
    b"LimitMEMLOCKSoft": b"t",
    b"LimitLOCKS": b"t",
    b"LimitLOCKSSoft": b"t",
    b"LimitSIGPENDING": b"t",
    b"LimitSIGPENDINGSoft": b"t",
    b"LimitMSGQUEUE": b"t",
    b"LimitMSGQUEUESoft": b"t",
    b"LimitNICE": b"t",
    b"LimitNICESoft": b"t",
    b"LimitRTPRIO": b"t",
    b"LimitRTPRIOSoft": b"t",
    b"LimitRTTIME": b"t",
    b"LimitRTTIMESoft": b"t",
    # cgroup
    b"DeviceAllow": b"a(ss)",  # [(device path or class, "r" / "w" / "m")], #119
    b"DevicePolicy": b"s",
    b"Slice": b"s",
    b"Delegate": b"b",
    b"CPUAccounting": b"b",
    b"MemoryAccounting": b"b",
    b"MemoryLow": b"t",
    b"MemoryLowScale": b"u",
    b"MemoryHigh": b"t",
    b"MemoryHighScale": b"u",
    b"MemoryMax": b"t",
    b"MemoryMaxScale": b"u",
    b"MemorySwapMax": b"t",
    b"MemorySwapMaxScale": b"u",
    b"OOMPolicy": b"s",
    b"OOMScoreAdjust": b"i",
    b"ManagedOOMSwap": b"s",
    b"ManagedOOMMemoryPressure": b"s",
    b"ManagedOOMMemoryPressureLimit": b"u",
    b"ManagedOOMMemoryPressureDurationUSec": b"t",
    b"ManagedOOMPreference": b"s",
    b"MemoryLimit": b"t",
    b"MemoryLimitScale": b"u",
    b"IOAccounting": b"b",
    b"BlockIOAccounting": b"b",
    b"TasksAccounting": b"b",
    b"TasksMax": b"t",
    b"TasksMaxScale": b"u",
    b"CPUQuota": lambda _, value: (b"CPUQuotaPerSecUSec", b"t", int(value * 10**6)),
    b"CPUQuotaPerSecUSec": b"t",
    b"CPUQuotaPeriodUSec": b"t",
    b"CPUWeight": b"t",
    b"StartupCPUWeight": b"t",
    b"AllowedCPUs": b"ay",
    b"StartupAllowedCPUs": b"ay",
    b"AllowedMemoryNodes": b"ay",
    b"StartupAllowedMemoryNodes": b"ay",
    b"IOWeight": b"t",
    b"StartupIOWeight": b"t",
    b"IODeviceWeight": b"a(st)",
    b"IOReadBandwidthMax": b"a(st)",
    b"IOWriteBandwidthMax": b"a(st)",
    b"IOReadIOPSMax": b"a(st)",
    b"IOWriteIOPSMax": b"a(st)",
    b"IODeviceLatencyTargetUSec": b"a(st)",
    b"MemoryMin": b"t",
    b"MemoryZSwapMax": b"t",
    b"MemoryZSwapWriteback": b"b",
    b"MemoryPressureWatch": b"s",
    b"MemoryPressureThresholdUSec": b"t",
    b"IPAccounting": b"b",
    b"IPAddressAllow": b"a(iayu)",
    b"IPAddressDeny": b"a(iayu)",
    # Timer properties
    b"TimersMonotonic": b"a(st)",
    b"TimersCalendar": b"a(ss)",
    b"WakeSystem": b"b",
    b"Persistent": b"b",
    # Socket Signatures
    b"BindIPv6Only": b"s",
    b"Backlog": b"u",
    b"TimeoutUSec": b"t",
    b"BindToDevice": b"s",
    b"SocketUser": b"s",
    b"SocketGroup": b"s",
    b"SocketMode": b"u",
    b"DirectoryMode": b"u",
    b"Accept": b"b",
    b"Writable": b"b",
    b"KeepAlive": b"b",
    b"KeepAliveTimeUSec": b"t",
    b"KeepAliveIntervalUSec": b"t",
    b"KeepAliveProbes": b"u",
    b"DeferAcceptUSec": b"t",
    b"NoDelay": b"b",
    b"Priority": b"i",
    b"ReceiveBuffer": b"t",
    b"SendBuffer": b"t",
    b"IPTOS": b"i",
    b"IPTTL": b"i",
    b"PipeSize": b"t",
    b"FreeBind": b"b",
    b"Transparent": b"b",
    b"Broadcast": b"b",
    b"PassCredentials": b"b",
    b"PassSecurity": b"b",
    b"RemoveOnStop": b"b",
    b"Listen": b"a(ss)",
    b"ListenStream": lambda _, value: (b"Listen", b"a(ss)", [(b"Stream", value)]),
    b"ListenDatagram": lambda _, value: (b"Listen", b"a(ss)", [(b"Datagram", value)]),
    b"ListenSequentialPacket": lambda _, value: (
        b"Listen",
        b"a(ss)",
        [(b"SequentialPacket", value)],
    ),
    b"ListenNetlink": lambda _, value: (b"Listen", b"a(ss)", [(b"Netlink", value)]),
    b"ListenSpecial": lambda _, value: (b"Listen", b"a(ss)", [(b"Special", value)]),
    b"ListenMessageQueue": lambda _, value: (
        b"Listen",
        b"a(ss)",
        [(b"MessageQueue", value)],
    ),
    b"ListenFIFO": lambda _, value: (b"Listen", b"a(ss)", [(b"FIFO", value)]),
    b"ListenUSBFunction": lambda _, value: (
        b"Listen",
        b"a(ss)",
        [(b"USBFunction", value)],
    ),
    b"Symlinks": b"as",
    b"Mark": b"i",
    b"MaxConnections": b"u",
    b"MaxConnectionsPerSource": b"u",
    b"MessageQueueMaxMessages": b"x",
    b"MessageQueueMessageSize": b"x",
    b"TCPCongestion": b"s",
    b"ReusePort": b"b",
    b"SmackLabel": b"s",
    b"SmackLabelIPIn": b"s",
    b"SmackLabelIPOut": b"s",
    b"ControlPID": b"u",
    b"Result": b"s",
    b"NConnections": b"u",
    b"NAccepted": b"u",
    b"NRefused": b"u",
    b"FileDescriptorName": b"s",
    b"SocketProtocol": b"i",
    b"TriggerLimitIntervalUSec": b"t",
    b"TriggerLimitBurst": b"u",
    b"UID": b"u",
    b"GID": b"u",
    b"Id": b"s",
    b"Names": b"as",
    b"Following": b"s",
    b"Upholds": b"as",
    b"UpheldBy": b"as",
    b"OnSuccess": b"as",
    b"OnSuccessOf": b"as",
    b"OnFailureOf": b"as",
    b"PropagatesStopTo": b"as",
    b"StopPropagatedFrom": b"as",
    b"SliceOf": b"as",
    b"AccessSELinuxContext": b"s",
    b"LoadState": b"s",
    b"ActiveState": b"s",
    b"FreezerState": b"s",
    b"SubState": b"s",
    b"FragmentPath": b"s",
    b"DropInPaths": b"as",
    b"UnitFileState": b"s",
    b"UnitFilePreset": b"s",
    b"CanStart": b"b",
    b"CanStop": b"b",
    b"CanReload": b"b",
    b"CanIsolate": b"b",
    b"CanClean": b"as",
    b"CanFreeze": b"b",
    b"OnSuccesJobMode": b"s",
    b"OnSuccessJobMode": b"s",
    b"NeedDaemonReload": b"b",
    b"Markers": b"as",
    b"JobTimeoutUSec": b"t",
    b"JobRunningTimeoutUSec": b"t",
    b"ConditionResult": b"b",
    b"AssertResult": b"b",
    b"Transient": b"b",
    b"Perpetual": b"b",
    b"StartLimitIntervalUSec": b"t",
    b"StartLimitBurst": b"u",
    b"StartLimitAction": b"s",
    b"FailureActionExitStatus": b"i",
    b"SuccessActionExitStatus": b"i",
    b"InvocationID": b"ay",
    b"Refs": b"as",
    b"RequiresOverridable": b"as",
    b"RequisiteOverridable": b"as",
    b"RequiredByOverridable": b"as",
    b"RequisiteOfOverridable": b"as",
    b"StartLimitInterval": b"t",
    b"StartLimitIntervalSec": b"t",
    # Extra
    b"_custom": lambda _, value: value,
}


class UnknownUnitPropertyError(KeyError):
    """A unit property missing from KNOWN_UNIT_SIGNATURES (still a KeyError)."""

    def __str__(self) -> str:
        return str(self.args[0])  # KeyError would show the repr of the message


def _signature(prop_name: bytes) -> UnitSignature:
    """The KNOWN_UNIT_SIGNATURES entry for `prop_name`."""
    try:
        return KNOWN_UNIT_SIGNATURES[prop_name]
    except KeyError:
        name = prop_name.decode(errors="replace")
        raise UnknownUnitPropertyError(
            f"pystemd doesn't know the D-Bus type of unit property {name!r}: add "
            f"it with pystemd.systemd1.unit_signatures.KNOWN_UNIT_SIGNATURES"
            f'[b"{name}"] = b"<signature>" (see `busctl introspect '
            f"org.freedesktop.systemd1 <unit path>`), and please open an issue"
        ) from None


def signature_array(
    properties: Mapping[str | bytes, Any] | Iterable[tuple[str | bytes, Any]],
) -> list[tuple[int, Any]]:
    """
    Encode `properties`, a dict or an iterable of (name, value) pairs, as a
    D-Bus a(sv), using each property's type from KNOWN_UNIT_SIGNATURES.
    """
    args = [(ord(b"a"), b"(sv)")]
    items = properties.items() if hasattr(properties, "items") else properties
    for prop_name, prop_value in items:
        if not isinstance(prop_name, (str, bytes)):
            raise TypeError(
                f"unit property names are str or bytes, not "
                f"{type(prop_name).__name__}: {prop_name!r}"
            )
        prop_name = x2char_star(prop_name)
        signature = _signature(prop_name)

        if callable(signature):
            prop_name, signature, prop_value = signature(prop_name, prop_value)

        args += [(ord(b"r"), b"sv"), (ord(b"s"), prop_name)]
        args += [(ord(b"v"), signature)]
        args += apply_signature(signature, [prop_value])
        args += [(-1, None), (-1, None)]
    args += [(-1, None)]

    return args
