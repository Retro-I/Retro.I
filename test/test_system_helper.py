import os
import sys
import unittest
from unittest import mock
from unittest.mock import MagicMock, patch

from freezegun import freeze_time

from test.helper.mock_netifaces import (
    mock_lan_netifaces,
    mock_none_netifaces,
    mock_wifi_netifaces,
)

strip_mock = {
    "isStripEnabled": True,
    "brightness": 100.0,
    "amountLeds": 38,
    "isStaticColor": False,
    "staticColor": "#6A540C",
}


class TestSystemHelper(unittest.TestCase):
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
    @patch("core.factories.helper_factories.create_strip_state")
    @patch("core.settings.pi.strip.PiStripSettings.get_strip_settings")
    def setUp(self, get_strip_settings, create_strip_state):
        get_strip_settings.return_value = strip_mock
        create_strip_state.return_value = MagicMock()

        from core.factories.helper_factories import create_system_helper

        self.system_helper = create_system_helper()

    def tearDown(self):
        os.environ["PARTY_MODE"] = "0"

    @patch("socket.gethostname")
    def test_get_hostname(self, mock_hostname):
        mock_hostname.return_value = "hostname"

        actual = self.system_helper.get_hostname()
        self.assertEqual(actual, "hostname")

    @mock.patch("os.system")
    @mock.patch("time.sleep")
    def test_shutdown_system(self, mock_sleep, mock_os_system_call):
        self.system_helper.shutdown_system()
        mock_sleep.assert_called_once_with(3)
        mock_os_system_call.assert_called_once_with("sudo shutdown -h 0")

    @mock.patch("os.system")
    @mock.patch("time.sleep")
    def test_restart_system(self, mock_sleep, mock_os_system_call):
        self.system_helper.restart_system()
        mock_sleep.assert_called_once_with(3)
        mock_os_system_call.assert_called_once_with("sudo reboot")

    @mock.patch("subprocess.run")
    def test_stop_app(self, mock_run):
        self.system_helper.stop_app()
        mock_run.assert_called_once_with(
            ["sudo", "systemctl", "--no-block", "stop", "retroi"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )

    @mock.patch("subprocess.run")
    def test_restart_app(self, mock_run):
        self.system_helper.restart_app()
        mock_run.assert_called_once_with(
            ["sudo", "systemctl", "--no-block", "restart", "retroi"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )

    @mock.patch.dict(os.environ, {"RETROI_WEB_MODE": "1"})
    @mock.patch("subprocess.run")
    def test_stop_web_app(self, mock_run):
        self.system_helper.stop_app()
        mock_run.assert_called_once_with(
            ["sudo", "systemctl", "--no-block", "stop", "retroi-web"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )

    @mock.patch.dict(os.environ, {"RETROI_WEB_MODE": "1"})
    @mock.patch("subprocess.run")
    def test_restart_web_app(self, mock_run):
        self.system_helper.restart_app()
        mock_run.assert_called_once_with(
            ["sudo", "systemctl", "--no-block", "restart", "retroi-web"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )

    @freeze_time("2026-01-14 20:00:00")
    def test_get_curr_date(self):
        actual = self.system_helper.get_curr_date()
        expected = "14.01.2026"
        self.assertEqual(actual, expected)

    def test_image_path_remote(self):
        actual = self.system_helper.get_img_path(
            "https://test.test.de/image.png"
        )
        expected = "https://test.test.de/image.png"
        self.assertEqual(actual, expected)

    @mock.patch("os.system")
    def test_change_curr_brightness(self, os_system_patch):
        with self.subTest("with int"):
            self.system_helper.change_screen_brightness(50)
            os_system_patch.assert_any_call(
                "xrandr --output HDMI-0 --brightness 0.5"
            )
            os_system_patch.assert_any_call(
                "xrandr --output HDMI-1 --brightness 0.5"
            )

        with self.subTest("with decimal"):
            self.system_helper.change_screen_brightness(12.3456)
            os_system_patch.assert_any_call(
                "xrandr --output HDMI-0 --brightness 0.123456"
            )
            os_system_patch.assert_any_call(
                "xrandr --output HDMI-1 --brightness 0.123456"
            )

    def test_get_curr_brightness(self):
        actual = self.system_helper.get_curr_brightness()
        expected_mocked = 100
        self.assertEqual(actual, expected_mocked)


class TestSystemHelperWifiNetwork(unittest.TestCase):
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
    @patch("core.factories.helper_factories.create_strip_state")
    @patch("core.settings.pi.strip.PiStripSettings.get_strip_settings")
    def setUp(self, get_strip_settings, create_strip_state):
        get_strip_settings.return_value = strip_mock
        create_strip_state.return_value = MagicMock()

        from core.factories.helper_factories import create_system_helper

        self.system_helper = create_system_helper()

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_default_interface_wifi(self, mock_ifaddresses, mock_gateways):
        mock_wifi_netifaces(mock_gateways, mock_ifaddresses)

        actual = self.system_helper.get_default_interface()
        self.assertEqual(actual, "wlan0")

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_is_connection_over_wifi(self, mock_ifaddresses, mock_gateways):
        mock_wifi_netifaces(mock_gateways, mock_ifaddresses)

        self.assertTrue(self.system_helper.is_connection_over_wifi())
        self.assertFalse(self.system_helper.is_connection_over_lan())

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_is_connection_over_lan(self, mock_ifaddresses, mock_gateways):
        mock_lan_netifaces(mock_gateways, mock_ifaddresses)

        self.assertTrue(self.system_helper.is_connection_over_lan())
        self.assertFalse(self.system_helper.is_connection_over_wifi())

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    @patch("subprocess.run")
    def test_get_current_ssid_wifi(
        self, ssid_mock, mock_ifaddresses, mock_gateways
    ):
        mock_wifi_netifaces(mock_gateways, mock_ifaddresses)

        ssid_mock.return_value = MagicMock(stdout=b"\rWIFI_SSID   \n")

        actual = self.system_helper.get_current_ssid()
        self.assertEqual(actual, "WIFI_SSID")

        @patch("netifaces.gateways")
        @patch("netifaces.ifaddresses")
        @patch("subprocess.run")
        def test_get_current_ssid_wifi(
            self, ssid_mock, mock_ifaddresses, mock_gateways
        ):
            mock_wifi_netifaces(mock_gateways, mock_ifaddresses)

            ssid_mock.return_value = MagicMock(stdout=b"\rWIFI_SSID   \n")

            actual = self.system_helper.get_current_ssid()
            self.assertEqual(actual, "WIFI_SSID")

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_get_ip_address_wifi(self, mock_ifaddresses, mock_gateways):
        mock_wifi_netifaces(mock_gateways, mock_ifaddresses)

        actual = self.system_helper.get_ip_address()
        self.assertEqual(actual, "192.168.2.106")

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_get_netmask_wifi(self, mock_ifaddresses, mock_gateways):
        mock_wifi_netifaces(mock_gateways, mock_ifaddresses)

        actual = self.system_helper.get_netmask()
        self.assertEqual(actual, "255.255.255.0")

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_get_mac_address_wifi(self, mock_ifaddresses, mock_gateways):
        mock_wifi_netifaces(mock_gateways, mock_ifaddresses)

        actual = self.system_helper.get_mac_address()
        self.assertEqual(actual, "XX:XX:XX:XX:XX:XX")


class TestSystemHelperLanNetwork(unittest.TestCase):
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
    @patch("core.factories.helper_factories.create_strip_state")
    @patch("core.settings.pi.strip.PiStripSettings.get_strip_settings")
    def setUp(self, get_strip_settings, create_strip_state):
        get_strip_settings.return_value = strip_mock
        create_strip_state.return_value = MagicMock()

        from core.factories.helper_factories import create_system_helper

        self.system_helper = create_system_helper()

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_default_interface_lan(self, mock_ifaddresses, mock_gateways):
        mock_lan_netifaces(mock_gateways, mock_ifaddresses)

        actual = self.system_helper.get_default_interface()
        self.assertEqual(actual, "eth0")

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    @patch("subprocess.run")
    def test_get_current_ssid_lan(
        self, ssid_mock, mock_ifaddresses, mock_gateways
    ):
        mock_lan_netifaces(mock_gateways, mock_ifaddresses)

        ssid_mock.return_value = MagicMock(stdout=b"\rWIFI_SSID   \n")

        actual = self.system_helper.get_current_ssid()
        self.assertEqual(actual, "")

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_get_ip_address_lan(self, mock_ifaddresses, mock_gateways):
        mock_lan_netifaces(mock_gateways, mock_ifaddresses)

        actual = self.system_helper.get_ip_address()
        self.assertEqual(actual, "192.168.2.100")

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_get_netmask_lan(self, mock_ifaddresses, mock_gateways):
        mock_lan_netifaces(mock_gateways, mock_ifaddresses)

        actual = self.system_helper.get_netmask()
        self.assertEqual(actual, "255.255.0.0")

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_get_mac_address_lan(self, mock_ifaddresses, mock_gateways):
        mock_lan_netifaces(mock_gateways, mock_ifaddresses)

        actual = self.system_helper.get_mac_address()
        self.assertEqual(actual, "AB:DE:EF:GH:IJ:KL")


class TestSystemHelperNoneNetwork(unittest.TestCase):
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
    @patch("core.factories.helper_factories.create_strip_state")
    @patch("core.settings.pi.strip.PiStripSettings.get_strip_settings")
    def setUp(self, get_strip_settings, create_strip_state):
        get_strip_settings.return_value = strip_mock
        create_strip_state.return_value = MagicMock()

        from core.factories.helper_factories import create_system_helper

        self.system_helper = create_system_helper()

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_default_interface_none(self, mock_ifaddresses, mock_gateways):
        mock_none_netifaces(mock_gateways, mock_ifaddresses)

        actual = self.system_helper.get_default_interface()
        self.assertEqual(actual, None)

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    @patch("subprocess.run")
    def test_get_current_ssid_none(
        self, ssid_mock, mock_ifaddresses, mock_gateways
    ):
        mock_none_netifaces(mock_gateways, mock_ifaddresses)

        ssid_mock.return_value = MagicMock(stdout=b"")

        actual = self.system_helper.get_current_ssid()
        self.assertEqual(actual, "")

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_get_ip_address_none(self, mock_ifaddresses, mock_gateways):
        mock_none_netifaces(mock_gateways, mock_ifaddresses)

        actual = self.system_helper.get_ip_address()
        self.assertEqual(actual, "")

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_get_netmask_none(self, mock_ifaddresses, mock_gateways):
        mock_none_netifaces(mock_gateways, mock_ifaddresses)

        actual = self.system_helper.get_netmask()
        self.assertEqual(actual, "")

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_get_mac_address_none(self, mock_ifaddresses, mock_gateways):
        mock_none_netifaces(mock_gateways, mock_ifaddresses)

        actual = self.system_helper.get_mac_address()
        self.assertEqual(actual, "")

    @patch("netifaces.gateways")
    @patch("netifaces.ifaddresses")
    def test_get_network_config_none(self, mock_ifaddresses, mock_gateways):
        mock_none_netifaces(mock_gateways, mock_ifaddresses)

        actual = self.system_helper.get_network_config()
        expected = {
            "ssid": "",
            "ip": "",
            "hostname": "",
            "subnetmask": "",
            "mac_address": "",
            "gateway": "",
            "dns": ["", ""],
        }
        self.assertEqual(actual, expected)
