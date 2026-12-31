import logging

import flet as ft

from core.factories.helper_factories import create_bluetooth_helper
from helper.responsive import responsive_width

logger = logging.getLogger(__name__)


class BluetoothDiscoveryToggle(ft.FilledButton):
    def __init__(self, on_dicovery_enabled, on_dicovery_disabled):
        super().__init__()
        self.bluetooth_helper = create_bluetooth_helper()
        self.ico_discovery_status = ft.Icon(
            ft.Icons.BLUETOOTH_DISABLED, size=20
        )
        self.txt_discovery_status = ft.Text(
            "Bluetooth nicht sichtbar", style=ft.TextStyle(size=20)
        )

        self.on_discovery_enabled = on_dicovery_enabled
        self.on_discovery_disabled = on_dicovery_disabled

        # Button attributes
        self.content = ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[self.ico_discovery_status, self.txt_discovery_status],
        )
        self.style = ft.ButtonStyle(bgcolor=ft.Colors.RED)
        self.width = responsive_width(500)
        self.height = 64
        self.on_click = lambda e: self.toggle_bluetooth_discovery()

    def enable_discovery(self):
        try:
            self.bluetooth_helper.bluetooth_discovery_on()
        except Exception:
            logger.exception("Bluetooth-Pairing-Modus konnte nicht starten")
            self.txt_discovery_status.value = "Pairing nicht verfügbar"
            self.ico_discovery_status.name = ft.Icons.BLUETOOTH_DISABLED
            self.style.bgcolor = ft.Colors.RED
            self.txt_discovery_status.update()
            self.ico_discovery_status.update()
            self.update()
            return

        self.txt_discovery_status.value = "Bluetooth sichtbar"
        self.ico_discovery_status.name = ft.Icons.BLUETOOTH
        self.style.bgcolor = ft.Colors.GREEN

        self.txt_discovery_status.update()
        self.ico_discovery_status.update()
        self.update()

        self.on_discovery_enabled()

    def disable_discovery(self):
        self.bluetooth_helper.bluetooth_discovery_off()
        self.txt_discovery_status.value = "Bluetooth nicht sichtbar"
        self.ico_discovery_status.name = ft.Icons.BLUETOOTH_DISABLED
        self.style.bgcolor = ft.Colors.RED

        self.txt_discovery_status.update()
        self.ico_discovery_status.update()
        self.update()

        self.on_discovery_disabled()

    def toggle_bluetooth_discovery(self):
        discovery_on = self.bluetooth_helper.is_discovery_on()
        if discovery_on:
            self.disable_discovery()
        else:
            self.enable_discovery()
