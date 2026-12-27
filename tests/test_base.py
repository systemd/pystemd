#!/usr/bin/env python3
#
# Copyright (c) 2017-present, Facebook, Inc.
# All rights reserved.
#
# This source code is licensed under the license found in the LICENSE file in
# the root directory of this source tree.
#

from unittest import TestCase
from unittest.mock import MagicMock, patch

from lxml import etree

from pystemd.base import SDObject, overwrite_interface_method


class TestContextManager(TestCase):
    def test_context(self):
        with patch.object(SDObject, "load") as load:
            with self.assertRaises(ZeroDivisionError), SDObject(b"d", b"p"):
                raise ZeroDivisionError("we should raise this error")
            # Do not use Mock.assert_called_once(), because its not
            # present in python3.5
            self.assertEqual(load.call_count, 1)


class TestLoad(TestCase):
    def setUp(self):
        xml = etree.fromstring(
            """<node>
            <interface name='non.sysd.interface'></interface>
            <interface name='org.freebeer.obj1.I1'>
                <property name='prop1' type='s'></property>
                <method name='meth1'>
                    <arg direction="in" type="s"/>
                </method>
            </interface>
            </node>"""
        )

        self.introspect_path_xml = xml

    def test_set_load(self):
        obj = SDObject(b"org.freebeer.obj1", b"path", bus=MagicMock())
        obj.get_introspect_xml = lambda: self.introspect_path_xml
        obj.load()

        self.assertIn("non.sysd.interface", obj._interfaces)
        self.assertIn("org.freebeer.obj1.I1", obj._interfaces)

        self.assertIn("prop1", obj.I1.properties)
        obj.I1.prop1  # getting a property
        # Do not use Mock.assert_called_once(), because its not
        # present in python3.5
        # pyrefly: ignore [missing-attribute]
        self.assertEqual(obj._bus.get_property.call_count, 1)

        self.assertIn("meth1", obj.I1.methods)
        obj.I1.meth1(b"arg1")  # just calling a method
        # Do not use Mock.assert_called_once(), because its not
        # present in python3.5
        # pyrefly: ignore [missing-attribute]
        self.assertEqual(obj._bus.call_method.call_count, 1)

        with self.assertRaises(TypeError):
            obj.I1.meth1()

        with self.assertRaises(TypeError):
            obj.I1.meth1("arg1", "extra args")


class TestInterfaceNames(TestCase):
    def load(self, destination, *interfaces):
        xml = etree.fromstring(
            "<node>%s</node>"
            % "".join(f"<interface name='{name}'></interface>" for name in interfaces)
        )
        obj = SDObject(destination, b"/path", bus=MagicMock())
        obj.get_introspect_xml = lambda: xml
        obj.load()
        return obj

    def test_interface_named_like_destination(self):
        obj = self.load(
            b"org.freedesktop.hostname1",
            "org.freedesktop.hostname1",
            "org.freedesktop.DBus.Properties",
        )
        interface = obj._interfaces["org.freedesktop.hostname1"]
        self.assertIs(obj.hostname1, interface)
        self.assertIs(getattr(obj, ""), interface)  # compatibility
        self.assertIs(
            obj.Properties, obj._interfaces["org.freedesktop.DBus.Properties"]
        )

    def test_dbus_daemon_interfaces(self):
        obj = self.load(
            b"org.freedesktop.DBus",
            "org.freedesktop.DBus",
            "org.freedesktop.DBus.Introspectable",
            "org.freedesktop.DBus.Properties",
        )
        self.assertIs(obj.DBus, obj._interfaces["org.freedesktop.DBus"])
        self.assertIs(
            obj.Introspectable, obj._interfaces["org.freedesktop.DBus.Introspectable"]
        )
        self.assertIs(
            obj.Properties, obj._interfaces["org.freedesktop.DBus.Properties"]
        )

    def test_interface_sharing_a_prefix_with_destination(self):
        # org.freedesktop.login10 is not under org.freedesktop.login1
        obj = self.load(b"org.freedesktop.login1", "org.freedesktop.login10")
        self.assertIn("org.freedesktop.login10", obj._interfaces)
        self.assertNotIn("0", vars(obj))


class TestGetItem(TestCase):
    def setUp(self):
        super().setUp()

        class FakeInterface:
            def __init__(self):
                self.properties = ["p"]
                self.methods = ["m"]

                self.p = "<fake property>"

            def m(self):
                return "<fake method>"

        self.destination, self.path = b"com.facebook.pystemd", b"/com/facebook/pystemd"
        self.fake_interface = FakeInterface()
        self.sd_obj = SDObject(self.destination, self.path)
        self.sd_obj._interfaces["myinterface"] = self.fake_interface

    def test_find_in_object(self):
        self.assertEqual(self.sd_obj.destination, self.destination)

    def test_find_property_in_interfaces(self):
        self.assertEqual(self.sd_obj.p, self.fake_interface.p)

    def test_find_method_in_interfaces(self):
        self.assertEqual(self.sd_obj.m(), self.fake_interface.m())


class TestOverwriteInterfaceMethod(TestCase):
    """Methods replaced with overwrite_interface_method (#120)"""

    def setUp(self):
        class Obj(SDObject):
            @overwrite_interface_method("org.freebeer.obj1.I1")
            def meth1(self, interface_name, arg, extra=None):
                return (interface_name, arg, extra)

            @overwrite_interface_method("org.freebeer.obj1.I1")
            @overwrite_interface_method("org.freebeer.obj1.I2")
            def meth2(self, interface_name, arg):
                return (interface_name, arg)

        xml = etree.fromstring(
            """<node>
            <interface name='org.freebeer.obj1.I1'>
                <method name='meth1'><arg direction="in" type="s"/></method>
                <method name='meth2'><arg direction="in" type="s"/></method>
            </interface>
            <interface name='org.freebeer.obj1.I2'>
                <method name='meth2'><arg direction="in" type="s"/></method>
            </interface>
            </node>"""
        )
        self.obj = Obj(b"org.freebeer.obj1", b"path", bus=MagicMock())
        self.obj.get_introspect_xml = lambda: xml
        self.obj.load()

    def test_through_the_interface(self):
        self.assertEqual(self.obj.I1.meth1(b"a"), (b"org.freebeer.obj1.I1", b"a", None))

    def test_on_the_object(self):
        # it used to take b"a" as interface_name and shift every argument
        self.assertEqual(self.obj.meth1(b"a"), (b"org.freebeer.obj1.I1", b"a", None))
        self.assertEqual(
            self.obj.meth1(b"a", extra=1), (b"org.freebeer.obj1.I1", b"a", 1)
        )

    def test_stacked(self):
        self.assertEqual(self.obj.I1.meth2(b"a"), (b"org.freebeer.obj1.I1", b"a"))
        self.assertEqual(self.obj.I2.meth2(b"a"), (b"org.freebeer.obj1.I2", b"a"))
        self.assertEqual(self.obj.meth2(b"a"), (b"org.freebeer.obj1.I2", b"a"))
        self.assertEqual(self.obj.meth2.__name__, "meth2")
