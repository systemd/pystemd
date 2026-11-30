#!/usr/bin/env python3
#
# Copyright (c) 2017-present, Facebook, Inc.
# All rights reserved.
#
# This source code is licensed under the license found in the LICENSE file in
# the root directory of this source tree.
#

from unittest import TestCase

import pystemd.systemd1.unit_signatures


class TestArraySignature(TestCase):
    def test_sample(self):
        self.assertEqual(
            pystemd.systemd1.unit_signatures.signature_array({"PrivateTmp": True}),
            [
                (ord(b"a"), b"(sv)"),
                (ord(b"r"), b"sv"),
                (ord(b"s"), b"PrivateTmp"),
                (ord(b"v"), b"b"),
                (ord(b"b"), True),
                (-1, None),
                (-1, None),
                (-1, None),
            ],
        )

    def test_list_of_pairs(self):
        # a(sv) as D-Bus sees it: the same result as the dict form
        self.assertEqual(
            pystemd.systemd1.unit_signatures.signature_array(
                [(b"CPUWeight", 200), ("PrivateTmp", True)]
            ),
            pystemd.systemd1.unit_signatures.signature_array(
                {"CPUWeight": 200, b"PrivateTmp": True}
            ),
        )

    def test_device_allow(self):
        # #119
        self.assertEqual(
            pystemd.systemd1.unit_signatures.signature_array(
                {"DeviceAllow": [(b"/dev/null", b"rw")]}
            ),
            [
                (ord(b"a"), b"(sv)"),
                (ord(b"r"), b"sv"),
                (ord(b"s"), b"DeviceAllow"),
                (ord(b"v"), b"a(ss)"),
                (ord(b"a"), b"(ss)"),
                (ord(b"r"), b"ss"),
                (ord(b"s"), b"/dev/null"),
                (ord(b"s"), b"rw"),
                (-1, None),
                (-1, None),
                (-1, None),
                (-1, None),
                (-1, None),
            ],
        )

    def test_unknown_property(self):
        with self.assertRaisesRegex(KeyError, "NotAProperty.*KNOWN_UNIT_SIGNATURES"):
            pystemd.systemd1.unit_signatures.signature_array({"NotAProperty": 1})

    def test_property_name_not_a_string(self):
        with self.assertRaisesRegex(TypeError, "str or bytes, not int"):
            pystemd.systemd1.unit_signatures.signature_array({123: 1})

    def test_signature_added_with_str_key(self):
        # what the workaround in #119 did: str key and value, not bytes
        signatures = pystemd.systemd1.unit_signatures.KNOWN_UNIT_SIGNATURES
        signatures["MyNewProperty"] = "as"
        try:
            self.assertEqual(
                pystemd.systemd1.unit_signatures.signature_array(
                    {b"MyNewProperty": [b"x"]}
                )[3],
                (ord(b"v"), b"as"),
            )
        finally:
            del signatures["MyNewProperty"]
