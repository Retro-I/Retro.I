import flet as ft

from components.dialogs.bluetooth_device_edit_dialog import (
    BluetoothDeviceEditDialog,
)
from components.scrollbar import with_scrollbar_space
from core.app_state import AppState
from core.factories.helper_factories import (
    create_bluetooth_helper,
    create_player_helper,
)
from helper.page_state import PageState


class BluetoothDeviceConnected:
    def __init__(self, on_connected, on_disconnected):
        self.bluetooth_helper = create_bluetooth_helper()

        self.listview = with_scrollbar_space(
            ft.ListView(
                spacing=10,
                expand=True,
            )
        )

        self.bluetooth_device_edit_dialog = BluetoothDeviceEditDialog()
        self.on_connected = on_connected
        self.on_disconnected = on_disconnected

        self.paired_devices = []
        self.connected_device_mac = ""
        self._rendered_connected_device_mac = None

        self.player = create_player_helper()

        PageState.page.add(self.bluetooth_device_edit_dialog)

    def update_connected_device(self):
        mac_address = self.bluetooth_helper.get_connected_device_mac()
        mac_address = mac_address.strip().upper()
        if mac_address == self.connected_device_mac:
            self.reload_devices()
            return False

        self.connected_device_mac = mac_address
        if mac_address:
            self.player.bluetooth_connected()
            self.on_connected()

        self.reload_devices()
        AppState.app_state.update_taskbar()
        return bool(mac_address)

    def initialize_connection_state(self):
        self.connected_device_mac = (
            self.bluetooth_helper.get_connected_device_mac().strip().upper()
        )

    def reload_devices(self):
        devices = self.bluetooth_helper.get_paired_devices()
        connected_mac = (
            self.bluetooth_helper.get_connected_device_mac().strip().upper()
        )
        if (
            devices == self.paired_devices
            and connected_mac == self._rendered_connected_device_mac
            and len(self.listview.controls) == len(devices)
        ):
            return

        controls = []
        for device in devices:
            name = device.get("name", "").strip() or "Unbekanntes Gerät"
            mac_address = device["mac_address"]
            is_connected = connected_mac == mac_address.strip().upper()
            row = ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.DONE,
                            visible=is_connected,
                            size=24,
                        ),
                        ft.Column(
                            controls=[
                                ft.Text(
                                    name,
                                    size=18,
                                    weight=ft.FontWeight.BOLD,
                                    max_lines=1,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                ),
                                ft.Text(mac_address, size=14),
                            ],
                            spacing=2,
                            expand=True,
                        ),
                        ft.IconButton(
                            icon=ft.Icons.MORE_VERT,
                            tooltip="Gerät entfernen",
                            on_click=lambda e, selected=device: (
                                self.on_device_long_click(selected)
                            ),
                        ),
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                border_radius=10,
                padding=ft.padding.Padding(12, 8, 12, 8),
                on_click=lambda e, selected=device: self.on_device_click(
                    selected
                ),
            )
            controls.append(row)
        self.listview.controls = controls
        self.listview.update()
        self.paired_devices = devices
        self._rendered_connected_device_mac = connected_mac

    def on_device_click(self, device):
        if self.bluetooth_helper.get_connected_device_mac().strip().upper() == (
            device["mac_address"].strip().upper()
        ):
            self.bluetooth_helper.disconnect(device["mac_address"])
            self.player.bluetooth_disconnected()
            self.on_disconnected()

        self.reload_devices()

    def on_device_long_click(self, device):
        def on_device_remove():
            self.bluetooth_helper.remove_device(device["mac_address"])
            self.reload_devices()

        self.bluetooth_device_edit_dialog.open_dialog(
            device["name"], on_device_remove
        )

    def get(self):
        return self.listview
