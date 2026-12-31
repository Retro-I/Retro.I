import subprocess
import sys
import unittest
from unittest.mock import MagicMock, patch

from helper.constants import Constants

constants = Constants()


strip_mock = {
    "isStripEnabled": True,
    "brightness": 100.0,
    "amountLeds": 38,
    "isStaticColor": False,
    "staticColor": "#6A540C",
}


class TestBluetoothHelper(unittest.TestCase):
    @patch.dict(sys.modules, {"alsaaudio": MagicMock()})
    @patch.dict(sys.modules, {"playsound3": MagicMock()})
    @patch.dict(sys.modules, {"cairosvg": MagicMock()})
    @patch.dict(sys.modules, {"numpy": MagicMock()})
    @patch.dict(sys.modules, {"joblib": MagicMock()})
    @patch.dict(sys.modules, {"sklearn.cluster": MagicMock()})
    @patch.dict(sys.modules, {"board": MagicMock()})
    @patch.dict(sys.modules, {"neopixel": MagicMock()})
    @patch.dict(sys.modules, {"adafruit_led_animation": MagicMock()})
    @patch.dict(sys.modules, {"adafruit_led_animation.color": MagicMock()})
    @patch.dict(
        sys.modules, {"adafruit_led_animation.animation.pulse": MagicMock()}
    )
    @patch("core.settings.pi.strip.PiStripSettings.get_strip_settings")
    def setUp(self, get_strip_settings):
        get_strip_settings.return_value = strip_mock

        from core.factories.helper_factories import create_bluetooth_helper

        self.bluetooth_helper = create_bluetooth_helper()

    @patch("os.system")
    def test_turn_on(self, mock):
        self.bluetooth_helper.turn_on()
        mock.assert_called_once_with("rfkill unblock 0")

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_turn_off(self, mock):
        self.bluetooth_helper.turn_off()
        mock.assert_any_call(
            ["rfkill", "block", "0"], stdout=subprocess.DEVNULL
        )

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_is_bluetooth_on(self, mock):
        mock.return_value = MagicMock(
            stdout=b"""hci0:   Type: Primary  Bus: UART
                   BD Address: D8:3A:DD:22:B0:45  ACL MTU: 1021:8  SCO MTU: 64:1
                   RUNNING
                   RX bytes:9638860 acl:28574 sco:0 events:740 errors:0
                   TX bytes:76395 acl:233 sco:0 commands:579 errors:0
            """
        )
        self.assertTrue(self.bluetooth_helper.is_bluetooth_on())
        mock.assert_any_call(["hciconfig"], stdout=subprocess.PIPE)

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_is_bluetooth_off(self, mock):
        mock.return_value = MagicMock(
            stdout=b"""hci0:   Type: Primary  Bus: UART
                   BD Address: D8:3A:DD:22:B0:45  ACL MTU: 1021:8  SCO MTU: 64:1
                   DOWN
                   RX bytes:9638860 acl:28574 sco:0 events:740 errors:0
                   TX bytes:76395 acl:233 sco:0 commands:579 errors:0
            """
        )
        self.assertFalse(self.bluetooth_helper.is_bluetooth_on())
        mock.assert_any_call(["hciconfig"], stdout=subprocess.PIPE)

    @patch("os.system")
    def test_discovery_on(self, mock):
        self.bluetooth_helper.bluetooth_discovery_on()
        mock.assert_any_call("bluetoothctl discoverable on")
        self.assertTrue(self.bluetooth_helper.discovery_on)

    @patch("os.system")
    def test_discovery_off(self, mock):
        self.bluetooth_helper.bluetooth_discovery_off()
        mock.assert_any_call("bluetoothctl discoverable off")
        self.assertFalse(self.bluetooth_helper.discovery_on)

    @patch.dict("os.environ", {"RETROI_WEB_MODE": "1"})
    @patch("core.helpers.pi.bluetooth.threading.Timer")
    @patch("core.helpers.pi.bluetooth.subprocess.run")
    @patch("core.helpers.pi.bluetooth.PiBluetoothHelper._start_pairing_agent")
    def test_web_discovery_starts_pairing_window(
        self, mock_start_agent, mock_run, mock_timer
    ):
        self.bluetooth_helper.bluetooth_discovery_on()

        mock_start_agent.assert_called_once_with()
        self.assertEqual(
            [command_call.args[0] for command_call in mock_run.call_args_list],
            [
                ["bluetoothctl", "pairable", "on"],
                ["bluetoothctl", "discoverable-timeout", "180"],
                ["bluetoothctl", "discoverable", "on"],
            ],
        )
        mock_timer.assert_called_once_with(
            180, self.bluetooth_helper.bluetooth_discovery_off
        )
        mock_timer.return_value.start.assert_called_once_with()
        self.assertTrue(self.bluetooth_helper.is_discovery_on())

    @patch.dict("os.environ", {"RETROI_WEB_MODE": "1"})
    @patch("core.helpers.pi.bluetooth.PiBluetoothHelper._stop_pairing_agent")
    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_web_discovery_off_disables_pairing(
        self, mock_run, mock_stop_agent
    ):
        self.bluetooth_helper.bluetooth_discovery_off()

        self.assertEqual(
            [command_call.args[0] for command_call in mock_run.call_args_list],
            [
                ["bluetoothctl", "pairable", "off"],
                ["bluetoothctl", "discoverable", "off"],
            ],
        )
        mock_stop_agent.assert_called_once_with()
        self.assertFalse(self.bluetooth_helper.is_discovery_on())

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_get_bluetooth_display_name(self, mock):
        mock.return_value = MagicMock(stdout=" Test-Name")
        actual = self.bluetooth_helper.get_bluetooth_display_name()
        expected = "Test-Name"
        self.assertEqual(actual, expected)

        mock.assert_any_call(
            'bluetoothctl show | grep "Alias:" | cut -d ":" -f2-',
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    @patch("os.system")
    def test_change_bluetooth_display_name(self, mock_system, mock_turn_on_off):
        mock_system.return_value = MagicMock()
        mock_turn_on_off.return_value = MagicMock()
        self.bluetooth_helper.change_bluetooth_display_name("Test-Name")
        mock_system.assert_any_call('bluetoothctl system-alias "Test-Name"')
        mock_turn_on_off.assert_called_once()

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_connect(self, mock_system):
        mock_system.return_value = MagicMock()
        self.bluetooth_helper.connect("AA:AA:AA:AA:AA:AA")
        mock_system.assert_any_call(
            ["bluetoothctl", "connect", "AA:AA:AA:AA:AA:AA"]
        )

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_disconnect(self, mock_system):
        mock_system.return_value = MagicMock()
        self.bluetooth_helper.disconnect("AA:AA:AA:AA:AA:AA")
        mock_system.assert_any_call(
            ["bluetoothctl", "disconnect", "AA:AA:AA:AA:AA:AA"]
        )

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    @patch(
        "core.helpers.pi.bluetooth.PiBluetoothHelper.get_connected_device_mac"
    )
    def test_disconnect_with_connected_device(
        self, mock_connected_mac, mock_system
    ):
        mock_connected_mac.return_value = "BB:BB:BB:BB:BB:BB"
        mock_system.return_value = MagicMock()
        self.bluetooth_helper.disconnect()
        mock_system.assert_any_call(
            ["bluetoothctl", "disconnect", "BB:BB:BB:BB:BB:BB"]
        )

    @patch("core.helpers.pi.bluetooth.subprocess.check_output")
    def test_get_paired_devices(self, mock_get_paired_devices):
        mock_get_paired_devices.return_value = "Device FF:FF:FF:FF:FF:FF Device_Name\nDevice FF:FF:FF:FF:FF:AB Device_Name2"

        actual = self.bluetooth_helper.get_paired_devices()
        expected = [
            {
                "name": "Device_Name",
                "mac_address": "FF:FF:FF:FF:FF:FF",
            },
            {
                "name": "Device_Name2",
                "mac_address": "FF:FF:FF:FF:FF:AB",
            },
        ]
        self.assertEqual(actual, expected)

        mock_get_paired_devices.assert_any_call(
            ["bluetoothctl", "devices", "Paired"], text=True
        )

    @patch("core.helpers.pi.bluetooth.subprocess.check_output")
    def test_get_paired_devices_filter_duplicates(
        self, mock_get_paired_devices
    ):
        mock_get_paired_devices.return_value = "Device FF:FF:FF:FF:FF:FF Device_Name\nDevice FF:FF:FF:FF:FF:FF Device_Name"

        actual = self.bluetooth_helper.get_paired_devices()
        expected = [
            {
                "name": "Device_Name",
                "mac_address": "FF:FF:FF:FF:FF:FF",
            }
        ]
        self.assertEqual(actual, expected)

        mock_get_paired_devices.assert_any_call(
            ["bluetoothctl", "devices", "Paired"], text=True
        )

    @patch("core.helpers.pi.bluetooth.subprocess.check_output")
    def test_get_paired_devices_empty_list(self, mock_get_paired_devices):
        mock_get_paired_devices.return_value = (
            "Device XX:XX:XX:XX:XX:XX Device_Name"
        )

        actual = self.bluetooth_helper.get_paired_devices()
        expected = []
        self.assertEqual(actual, expected)

        mock_get_paired_devices.assert_any_call(
            ["bluetoothctl", "devices", "Paired"], text=True
        )

    @patch("core.helpers.pi.bluetooth.subprocess.check_output")
    def test_get_paired_devices_accepts_lowercase_mac_and_empty_name(
        self, mock_get_paired_devices
    ):
        mock_get_paired_devices.return_value = (
            "  Device aa:bb:cc:dd:ee:ff   Headphones  \n"
            "Device 11:22:33:44:55:66"
        )

        self.assertEqual(
            self.bluetooth_helper.get_paired_devices(),
            [
                {
                    "name": "Headphones",
                    "mac_address": "aa:bb:cc:dd:ee:ff",
                },
                {
                    "name": "",
                    "mac_address": "11:22:33:44:55:66",
                },
            ],
        )

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_remove_device(self, mock_system):
        mock_system.return_value = MagicMock()
        self.bluetooth_helper.remove_device("AA:AA:AA:AA:AA:AA")
        mock_system.assert_any_call(
            ["bluetoothctl", "remove", "AA:AA:AA:AA:AA:AA"]
        )

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_get_connected_device(self, mock_system):
        mock_system.return_value = MagicMock(
            stdout=b"Device AA:AA:AA:AA:AA:AA Test-Name"
        )
        actual = self.bluetooth_helper.get_connected_device()
        expected = "Device AA:AA:AA:AA:AA:AA Test-Name"
        self.assertEqual(actual, expected)
        mock_system.assert_any_call(
            ["bluetoothctl", "devices", "Connected"],
            stdout=subprocess.PIPE,
        )

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_get_connected_device_empty(self, mock_system):
        mock_system.return_value = MagicMock(stdout=b"")
        actual = self.bluetooth_helper.get_connected_device()
        expected = ""
        self.assertEqual(actual, expected)
        mock_system.assert_any_call(
            ["bluetoothctl", "devices", "Connected"],
            stdout=subprocess.PIPE,
        )

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_get_connected_device_name(self, mock_system):
        mock_system.return_value = MagicMock(
            stdout=b"Device AA:AA:AA:AA:AA:AA Test-Name"
        )
        actual = self.bluetooth_helper.get_connected_device_name()
        expected = "Test-Name"
        self.assertEqual(actual, expected)
        mock_system.assert_any_call(
            ["bluetoothctl", "devices", "Connected"],
            stdout=subprocess.PIPE,
        )

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_get_connected_device_name_empty(self, mock_system):
        mock_system.return_value = MagicMock(stdout=b"")
        actual = self.bluetooth_helper.get_connected_device_name()
        expected = ""
        self.assertEqual(actual, expected)
        mock_system.assert_any_call(
            ["bluetoothctl", "devices", "Connected"],
            stdout=subprocess.PIPE,
        )

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_get_connected_device_mac(self, mock_system):
        mock_system.return_value = MagicMock(
            stdout=b"Device AA:AA:AA:AA:AA:AA Test-Name"
        )
        actual = self.bluetooth_helper.get_connected_device_mac()
        expected = "AA:AA:AA:AA:AA:AA"
        self.assertEqual(actual, expected)
        mock_system.assert_any_call(
            ["bluetoothctl", "devices", "Connected"],
            stdout=subprocess.PIPE,
        )

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_get_connected_device_mac_empty(self, mock_system):
        mock_system.return_value = MagicMock(stdout=b"")
        actual = self.bluetooth_helper.get_connected_device_mac()
        expected = ""
        self.assertEqual(actual, expected)
        mock_system.assert_any_call(
            ["bluetoothctl", "devices", "Connected"],
            stdout=subprocess.PIPE,
        )

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_get_connected_device_mac_with_whitespace_and_multiple_lines(
        self, mock_system
    ):
        mock_system.return_value = MagicMock(
            stdout=(
                b"  Device AA:AA:AA:AA:AA:AA Headphones Name  \n"
                b"Device BB:BB:BB:BB:BB:BB Another Device"
            )
        )

        self.assertEqual(
            self.bluetooth_helper.get_connected_device_mac(),
            "AA:AA:AA:AA:AA:AA",
        )
        self.assertEqual(
            self.bluetooth_helper.get_connected_device_name(),
            "Headphones Name",
        )

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_is_connected(self, mock_system):
        mock_system.return_value = MagicMock(
            stdout=b"Device AA:AA:AA:AA:AA:AA Test-Name"
        )
        self.assertTrue(self.bluetooth_helper.is_connected())
        mock_system.assert_any_call(
            ["bluetoothctl", "devices", "Connected"],
            stdout=subprocess.PIPE,
        )

    @patch("core.helpers.pi.bluetooth.subprocess.run")
    def test_is_not_connected(self, mock_system):
        mock_system.return_value = MagicMock(stdout=b"")
        self.assertFalse(self.bluetooth_helper.is_connected())
        mock_system.assert_any_call(
            ["bluetoothctl", "devices", "Connected"],
            stdout=subprocess.PIPE,
        )
