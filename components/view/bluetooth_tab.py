import logging
import threading
import time

import flet as ft

from components.bluetooth_device_connected import BluetoothDeviceConnected
from components.bluetooth_discovery_toggle import BluetoothDiscoveryToggle
from components.dialogs.bluetooth_display_name_dialog import (
    BluetoothDisplayNameDialog,
)
from core.factories.helper_factories import create_bluetooth_helper
from helper.page_state import PageState

logger = logging.getLogger(__name__)


class BluetoothTab(ft.Column):
    btn_toggle_discovery = None
    device_connected = None
    update_device_connection = False
    bluetooth_device_edit_dialog = None

    def __init__(self):
        super().__init__()
        self.bluetooth_helper = create_bluetooth_helper()
        self.update_device_connection = False
        self._connection_thread = None
        self.bluetooth_display_name = ft.TextSpan(
            "", style=ft.TextStyle(size=20, weight=ft.FontWeight.BOLD)
        )
        self.bluetooth_display_name_text = ft.Text(
            spans=[ft.TextSpan("Anzeigename: "), self.bluetooth_display_name]
        )

        self.btn_toggle_discovery = BluetoothDiscoveryToggle(
            self.start_bluetooth_update_process,
            self.stop_bluetooth_update_process,
        )
        self.device_connected = BluetoothDeviceConnected(
            self.on_bluetooth_connected, self.show
        )

        self.bluetooth_display_name_dialog = BluetoothDisplayNameDialog(
            self.show
        )
        PageState.page.add(self.bluetooth_display_name_dialog)

        self.alignment = ft.alignment.center
        self.expand = True
        self.visible = False
        self.controls = [
            ft.Row(
                spacing=16,
                wrap=True,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    self.btn_toggle_discovery,
                ],
            ),
            ft.Row(
                spacing=16,
                wrap=True,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    self.bluetooth_display_name_text,
                    ft.FilledButton(
                        "Ändern",
                        on_click=lambda e: self.open_change_bluetooth_display_name_dialog(),  # noqa:E501
                    ),
                ],
            ),
            ft.Divider(),
            ft.Text(
                "Gekoppelte Geräte:",
                size=20,
                weight=ft.FontWeight.BOLD,
                text_align=ft.TextAlign.LEFT,
            ),
            self.device_connected.get(),
        ]

    def show(self):
        try:
            self.device_connected.initialize_connection_state()
            self.device_connected.reload_devices()
            self.start_bluetooth_update_process()
        except Exception:
            logger.exception(
                "Gekoppelte Bluetooth-Geräte konnten nicht geladen werden"
            )

        try:
            self.bluetooth_display_name.text = (
                self.bluetooth_helper.get_bluetooth_display_name()
            )
            self.bluetooth_display_name_text.update()
        except Exception:
            logger.exception(
                "Bluetooth-Anzeigename konnte nicht geladen werden"
            )
            self.bluetooth_display_name.text = "Nicht verfügbar"
            self.bluetooth_display_name_text.update()

        self.visible = True
        self.update()

    def hide(self):
        self.visible = False
        self.update_device_connection = False
        self.update()

    def open_change_bluetooth_display_name_dialog(self):
        self.bluetooth_display_name_dialog.open_dialog()

    def update_connected_device(self):
        while self.update_device_connection:
            try:
                self.device_connected.update_connected_device()
            except Exception:
                logger.exception(
                    "Bluetooth-Geräteliste konnte nicht aktualisiert werden"
                )
            time.sleep(1)

    def on_bluetooth_connected(self):
        self.btn_toggle_discovery.disable_discovery()
        threading.Thread(
            target=self.refresh_paired_devices_after_connection,
            daemon=True,
        ).start()

    def refresh_paired_devices_after_connection(self):
        for delay in (1, 2, 3):
            time.sleep(delay)
            if not self.visible:
                continue
            try:
                self.device_connected.reload_devices()
            except Exception:
                logger.exception(
                    "Gekoppelte Bluetooth-Geräte konnten "
                    "nicht aktualisiert werden"
                )

    def start_bluetooth_update_process(self):
        self.update_device_connection = True
        self.process_bluetooth_connection()

    def stop_bluetooth_update_process(self):
        self.update_device_connection = False

    def process_bluetooth_connection(self):
        if (
            self._connection_thread is not None
            and self._connection_thread.is_alive()
        ):
            return

        process = threading.Thread(
            target=self.update_connected_device, daemon=True
        )
        self._connection_thread = process
        process.start()

    def get_btn_toggle(self):
        return self.btn_toggle_discovery

    def get_device_connected(self):
        return self.device_connected
